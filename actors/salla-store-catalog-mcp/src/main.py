from __future__ import annotations

import asyncio
import datetime
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from apify import Actor

SALLA_PRODUCTS_API = "https://api.salla.dev/store/v1/products"
PRODUCT_EVENT_NAME = "product-result"

STORE_ID_PATTERNS = [
    re.compile(r"cdn\.files\.salla\.network/theme/(\d+)", re.IGNORECASE),
    re.compile(r"store_id[\"']?\s*[:=]\s*[\"']?(\d{5,15})", re.IGNORECASE),
    re.compile(r"\"store\"\s*:\s*\{[^}]*\"id\"\s*:\s*(\d{5,15})", re.IGNORECASE),
    re.compile(r"salla-store-id[\"'][^>]*content=[\"'](\d{5,15})[\"']", re.IGNORECASE),
]


def to_number(val: Any) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, dict) and "amount" in val:
        return to_number(val.get("amount"))
    try:
        return float(str(val).strip())
    except (ValueError, TypeError):
        return None


def extract_store_id_from_html(html_text: str) -> str | None:
    for pat in STORE_ID_PATTERNS:
        m = pat.search(html_text)
        if m:
            return m.group(1)
    return None


async def resolve_store_id(client: httpx.AsyncClient, store_url: str) -> str | None:
    try:
        r = await client.get(store_url)
        if r.status_code == 200:
            sid = extract_store_id_from_html(r.text)
            if sid:
                return sid
    except Exception as exc:
        Actor.log.warning(f"Failed to fetch storefront HTML for {store_url}: {exc}")
    return None


def transform_product(p: dict[str, Any], store_id: str, store_url: str | None, scraped_at: str) -> dict[str, Any]:
    brand_obj = p.get("brand")
    brand_name = brand_obj.get("name") if isinstance(brand_obj, dict) else (str(brand_obj) if brand_obj else None)

    cat_obj = p.get("category")
    cat_name = cat_obj.get("name") if isinstance(cat_obj, dict) else (str(cat_obj) if cat_obj else None)

    rating_obj = p.get("rating")
    rating_val = None
    rating_cnt = None
    if isinstance(rating_obj, dict):
        rating_val = to_number(rating_obj.get("stars") or rating_obj.get("rating"))
        cnt = rating_obj.get("count")
        rating_cnt = int(cnt) if isinstance(cnt, (int, float)) else None

    img_obj = p.get("image")
    img_url = img_obj.get("url") if isinstance(img_obj, dict) else (p.get("original_image") or None)

    qty = p.get("quantity")
    qty_int = int(qty) if isinstance(qty, (int, float)) else None

    return {
        "storeUrl": store_url,
        "storeId": store_id,
        "productId": str(p.get("id") or ""),
        "sku": p.get("sku"),
        "gtin": p.get("gtin"),
        "mpn": p.get("mpn"),
        "name": p.get("name") or "",
        "brand": brand_name,
        "category": cat_name,
        "price": to_number(p.get("price")),
        "regularPrice": to_number(p.get("regular_price")),
        "salePrice": to_number(p.get("sale_price")),
        "currency": p.get("currency"),
        "isOnSale": bool(p.get("is_on_sale", False)),
        "isAvailable": bool(p.get("is_available", False)),
        "isOutOfStock": bool(p.get("is_out_of_stock", False)),
        "quantity": qty_int,
        "rating": rating_val,
        "ratingCount": rating_cnt,
        "discountEnds": p.get("discount_ends"),
        "imageUrl": img_url,
        "productUrl": p.get("url"),
        "scrapedAt": scraped_at,
    }


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        store_urls = [str(u).strip() for u in (inp.get("storeUrls") or []) if str(u).strip()]
        store_ids_direct = [str(s).strip() for s in (inp.get("storeIdentifiers") or []) if str(s).strip()]
        category_id = str(inp.get("categoryId") or "").strip()
        only_in_stock = bool(inp.get("onlyInStock", False))
        only_on_sale = bool(inp.get("onlyOnSale", False))
        max_per_store = max(1, int(inp.get("maxProductsPerStore") or 100))

        proxy_url: str | None = None
        proxy_cfg = inp.get("proxyConfiguration")
        if isinstance(proxy_cfg, dict) and (proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")):
            pc = await Actor.create_proxy_configuration(actor_proxy_input=proxy_cfg)
            if pc:
                proxy_url = await pc.new_url()

        base_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept-Language": "ar,en-US;q=0.9,en;q=0.8",
        }

        targets: list[tuple[str, str | None]] = [(sid, None) for sid in store_ids_direct]
        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        stores_ok = 0
        stores_failed = 0

        async with httpx.AsyncClient(headers=base_headers, timeout=30.0, follow_redirects=True, proxy=proxy_url) as client:
            for url in store_urls:
                sid = await resolve_store_id(client, url)
                if sid:
                    Actor.log.info(f"Resolved Store-Identifier={sid} for {url}")
                    targets.append((sid, url))
                else:
                    stores_failed += 1
                    Actor.log.warning(f"Could not resolve Store-Identifier from {url}")

            seen_sids: set[str] = set()
            for sid, surl in targets:
                if sid in seen_sids:
                    continue
                seen_sids.add(sid)

                origin = "https://salla.sa"
                if surl:
                    pu = urlparse(surl)
                    if pu.scheme and pu.netloc:
                        origin = f"{pu.scheme}://{pu.netloc}"

                api_headers = {
                    **base_headers,
                    "Accept": "application/json",
                    "Store-Identifier": sid,
                    "Origin": origin,
                    "Referer": f"{origin}/",
                }

                next_url: str | None = SALLA_PRODUCTS_API
                if category_id:
                    next_url = f"{SALLA_PRODUCTS_API}?source=categories&source_value[]={category_id}"

                store_pushed = 0
                page_num = 1
                store_had_success = False

                while next_url and store_pushed < max_per_store:
                    resp = None
                    for attempt in range(4):
                        try:
                            r = await client.get(next_url, headers=api_headers)
                            if r.status_code == 200:
                                resp = r
                                break
                            if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                                await asyncio.sleep((1.5 ** attempt) + 0.5)
                                continue
                            Actor.log.warning(f"Salla API HTTP {r.status_code} for store {sid} on page {page_num}")
                            break
                        except (httpx.TimeoutException, httpx.TransportError) as exc:
                            if attempt < 3:
                                await asyncio.sleep((1.5 ** attempt) + 0.5)
                                continue
                            Actor.log.warning(f"Salla API error for store {sid}: {exc}")
                            break

                    if resp is None:
                        break

                    store_had_success = True
                    payload = resp.json()
                    items = payload.get("data") or []
                    if not items:
                        break

                    batch: list[dict[str, Any]] = []
                    for item in items:
                        rec = transform_product(item, sid, surl, scraped_at)
                        if only_in_stock and not rec["isAvailable"]:
                            continue
                        if only_on_sale and not rec["isOnSale"]:
                            continue
                        batch.append(rec)

                    rem = max_per_store - store_pushed
                    batch = batch[:rem]
                    if batch:
                        charge_res = await Actor.push_data(batch, charged_event_name=PRODUCT_EVENT_NAME)
                        store_pushed += len(batch)
                        total_pushed += len(batch)
                        Actor.log.info(
                            f"Store {sid} page {page_num}: pushed {len(batch)} products (store total: {store_pushed})"
                        )
                        if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                            Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                            next_url = None
                            break

                    cursor = payload.get("cursor") or {}
                    next_url = cursor.get("next") if isinstance(cursor, dict) else None
                    page_num += 1

                if store_had_success:
                    stores_ok += 1
                else:
                    stores_failed += 1

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "storesSucceeded": stores_ok,
                "storesFailed": stores_failed,
                "totalProductsPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Stores OK={stores_ok}, Failed={stores_failed}, Total Products Pushed={total_pushed}.")
