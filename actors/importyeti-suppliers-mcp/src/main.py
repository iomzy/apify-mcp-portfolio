from __future__ import annotations

import asyncio
import datetime
import json
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from apify import Actor

try:
    from impit import AsyncClient as ImpitAsyncClient
except ImportError:
    ImpitAsyncClient = None

COMPANY_EVENT_NAME = "company-result"
RSC_CHUNK_RE = re.compile(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', re.DOTALL)


def normalize_company_slug(raw: str) -> str | None:
    val = (raw or "").strip()
    if not val:
        return None
    if "://" in val or "importyeti.com" in val.lower():
        if "://" not in val:
            val = "https://" + val
        parsed = urlparse(val)
        parts = [p for p in parsed.path.split("/") if p]
        if "company" in parts:
            idx = parts.index("company")
            if idx + 1 < len(parts):
                return parts[idx + 1].strip().lower()
        return parts[-1].strip().lower() if parts else None
    return val.strip("/").lower().replace(" ", "-")


def extract_company_object(html_text: str) -> dict[str, Any] | None:
    chunks = RSC_CHUNK_RE.findall(html_text)
    if not chunks:
        return None
    parts: list[str] = []
    for c in chunks:
        try:
            parts.append(json.loads(f'"{c}"'))
        except Exception:
            parts.append(c)
    unescaped = "".join(parts)
    idx = unescaped.find('"total_shipments"')
    if idx == -1:
        return None
    dec = json.JSONDecoder()
    window_start = max(0, idx - 8000)
    for m in re.finditer(r'\{(?="[^"]+":)', unescaped[window_start:idx]):
        pos = window_start + m.start()
        try:
            obj, _ = dec.raw_decode(unescaped, pos)
            if isinstance(obj, dict) and "total_shipments" in obj:
                return obj
        except Exception:
            continue
    return None


def transform_company(
    slug: str,
    obj: dict[str, Any],
    max_suppliers: int,
    max_bols: int,
    max_hs: int,
    scraped_at: str,
) -> dict[str, Any]:
    raw_vendors = obj.get("vendor_table") or []
    suppliers = []
    for v in raw_vendors[:max_suppliers]:
        if not isinstance(v, dict):
            continue
        suppliers.append({
            "name": v.get("vendor_name"),
            "country": v.get("vendor_address_country"),
            "countryCode": v.get("vendor_address_country_code"),
            "location": v.get("vendor_address_location"),
            "address": v.get("vendor_address"),
            "shipments12m": v.get("shipments_12m"),
            "totalShipments": v.get("total_shipments") or v.get("shipments"),
            "shipmentPct": v.get("shipments_perc") or v.get("percent"),
        })

    raw_hs = obj.get("company_hs_codes") or []
    hs_codes = []
    for h in raw_hs[:max_hs]:
        if not isinstance(h, dict):
            continue
        hs_codes.append({
            "hsCode": h.get("hs_code"),
            "description": h.get("description"),
            "shipments": h.get("shipments"),
            "weightKg": h.get("weight"),
            "teu": h.get("teu"),
        })

    raw_bols = obj.get("minimal_bol") or []
    bols = []
    for b in raw_bols[:max_bols]:
        if not isinstance(b, dict):
            continue
        org = b.get("organization") or {}
        bols.append({
            "date": b.get("date"),
            "bolNumber": b.get("bol"),
            "masterBol": b.get("masterBol"),
            "billCode": b.get("billCode"),
            "supplierName": org.get("title") if isinstance(org, dict) else None,
            "supplierCountry": org.get("addressCountry") if isinstance(org, dict) else None,
        })

    top_sup = suppliers[0] if suppliers else {}
    est_cost = obj.get("total_shipping_cost")
    est_cost_num = round(float(est_cost), 2) if isinstance(est_cost, (int, float)) else None

    return {
        "companySlug": slug,
        "companyName": obj.get("company_name") or slug,
        "alsoKnownAs": obj.get("company_also_known_names") or [],
        "address": obj.get("company_address"),
        "country": obj.get("company_address_country_name") or obj.get("company_address_country"),
        "countryCode": obj.get("company_address_country"),
        "website": obj.get("company_website"),
        "totalShipments": obj.get("total_shipments"),
        "shipments12m": obj.get("shipments_12m"),
        "estTotalShippingCostUsd": est_cost_num,
        "topSupplierName": top_sup.get("name"),
        "topSupplierCountry": top_sup.get("country"),
        "suppliersCount": len(suppliers),
        "suppliers": suppliers,
        "topHsCodes": hs_codes,
        "recentBols": bols,
        "sourceUrl": f"https://www.importyeti.com/company/{slug}",
        "scrapedAt": scraped_at,
    }


async def fetch_html(url: str, proxy_url: str | None) -> tuple[int | None, str]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    if ImpitAsyncClient is not None:
        try:
            kwargs: dict[str, Any] = {"browser": "chrome", "timeout": 30.0, "follow_redirects": True}
            if proxy_url:
                kwargs["proxy"] = proxy_url
            async with ImpitAsyncClient(**kwargs) as client:
                r = await client.get(url, headers=headers)
                return r.status_code, r.text
        except Exception as exc:
            Actor.log.warning(f"impit request failed for {url}: {exc}; falling back to httpx")

    async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True, proxy=proxy_url) as client:
        r = await client.get(url)
        return r.status_code, r.text


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        raw_slugs = inp.get("companySlugs") or []
        if isinstance(raw_slugs, str):
            raw_slugs = [s.strip() for s in raw_slugs.split(",") if s.strip()]

        slugs: list[str] = []
        seen: set[str] = set()
        for raw in raw_slugs:
            s = normalize_company_slug(str(raw))
            if s and s not in seen:
                seen.add(s)
                slugs.append(s)

        if not slugs:
            Actor.log.warning("No companySlugs provided; exiting cleanly.")
            return

        max_suppliers = max(0, min(50, int(inp.get("maxSuppliersPerCompany", 25))))
        max_bols = max(0, min(50, int(inp.get("maxRecentBols", 10))))
        max_hs = max(0, min(25, int(inp.get("maxHsCodes", 10))))

        proxy_cfg_obj = None
        proxy_cfg = inp.get("proxyConfiguration")
        if isinstance(proxy_cfg, dict) and (proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")):
            proxy_cfg_obj = await Actor.create_proxy_configuration(actor_proxy_input=proxy_cfg)

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        ok_count = 0
        fail_count = 0

        for idx, slug in enumerate(slugs):
            if idx > 0:
                await asyncio.sleep(1.0)
            url = f"https://www.importyeti.com/company/{slug}"
            obj = None

            for attempt in range(3):
                proxy_url = await proxy_cfg_obj.new_url() if proxy_cfg_obj else None
                try:
                    status, text = await fetch_html(url, proxy_url)
                    if status == 200:
                        obj = extract_company_object(text)
                        if obj:
                            break
                        Actor.log.warning(f"No RSC company payload found for '{slug}' (attempt {attempt + 1})")
                    elif status == 404:
                        Actor.log.warning(f"Company '{slug}' not found on ImportYeti (HTTP 404)")
                        break
                    else:
                        Actor.log.warning(f"HTTP {status} for '{slug}' (attempt {attempt + 1})")
                except Exception as exc:
                    Actor.log.warning(f"Error fetching '{slug}' (attempt {attempt + 1}): {exc}")
                await asyncio.sleep(1.5 * (attempt + 1))

            if not obj:
                fail_count += 1
                continue

            rec = transform_company(slug, obj, max_suppliers, max_bols, max_hs, scraped_at)
            charge_res = await Actor.push_data(rec, charged_event_name=COMPANY_EVENT_NAME)
            ok_count += 1
            total_pushed += 1
            Actor.log.info(
                f"Extracted '{rec['companyName']}': totalShipments={rec['totalShipments']}, "
                f"suppliers={rec['suppliersCount']}, topSupplier={rec['topSupplierName']}"
            )
            if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                break

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "companiesRequested": len(slugs),
                "companiesSucceeded": ok_count,
                "companiesFailed": fail_count,
                "totalProfilesPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Succeeded={ok_count}, Failed={fail_count}, Pushed={total_pushed}.")
