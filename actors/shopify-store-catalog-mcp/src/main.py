from __future__ import annotations

import asyncio
import datetime
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from apify import Actor

PRODUCT_EVENT_NAME = "product-result"
HTML_RE = re.compile(r"<[^>]+>")


def parse_store_target(raw: str, explicit_collection: str) -> tuple[str, str, str]:
    """Return (base_url, domain, collection_handle)."""
    val = (raw or "").strip()
    if not val:
        return "", "", ""
    if "://" not in val:
        val = "https://" + val
    parsed = urlparse(val)
    domain = parsed.netloc.lower()
    base_url = f"{parsed.scheme}://{domain}"
    col = explicit_collection.strip().strip("/")
    parts = [p for p in parsed.path.split("/") if p]
    if not col and len(parts) >= 2 and parts[0].lower() == "collections":
        col = parts[1].strip()
    return base_url, domain, col


def to_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        return round(float(str(val).strip()), 2)
    except (ValueError, TypeError):
        return None


def strip_html(raw_html: str | None) -> str | None:
    if not raw_html:
        return None
    txt = " ".join(HTML_RE.sub(" ", raw_html).split())
    return txt[:1500] if txt else None


def normalize_tags(raw_tags: Any) -> list[str]:
    if isinstance(raw_tags, list):
        return [str(t).strip() for t in raw_tags if str(t).strip()]
    if isinstance(raw_tags, str):
        return [t.strip() for t in raw_tags.split(",") if t.strip()]
    return []


def build_records(
    product: dict[str, Any],
    base_url: str,
    domain: str,
    flatten_variants: bool,
    only_in_stock: bool,
    only_on_sale: bool,
    scraped_at: str,
) -> list[dict[str, Any]]:
    handle = str(product.get("handle") or "")
    title = str(product.get("title") or "")
    vendor = product.get("vendor")
    ptype = product.get("product_type")
    tags = normalize_tags(product.get("tags"))
    images = product.get("images") or []
    first_img = images[0].get("src") if (images and isinstance(images[0], dict)) else None
    product_url = f"{base_url}/products/{handle}" if handle else base_url
    variants = product.get("variants") or []
    desc_text = strip_html(product.get("body_html"))

    if not flatten_variants:
        prices = [to_float(v.get("price")) for v in variants if isinstance(v, dict)]
        prices = [p for p in prices if p is not None]
        compares = [to_float(v.get("compare_at_price")) for v in variants if isinstance(v, dict)]
        compares = [c for c in compares if c is not None]
        min_price = min(prices) if prices else None
        max_compare = max(compares) if compares else None
        is_sale = bool(min_price is not None and max_compare is not None and max_compare > min_price)
        disc_pct = round(((max_compare - min_price) / max_compare) * 100, 1) if is_sale and max_compare else None
        any_avail = any(bool(v.get("available")) for v in variants if isinstance(v, dict))
        if only_in_stock and not any_avail:
            return []
        if only_on_sale and not is_sale:
            return []
        return [{
            "storeDomain": domain,
            "productId": product.get("id"),
            "handle": handle,
            "title": title,
            "vendor": vendor,
            "productType": ptype,
            "tags": tags,
            "variantId": None,
            "variantTitle": f"{len(variants)} variants",
            "sku": variants[0].get("sku") if (variants and isinstance(variants[0], dict)) else None,
            "price": min_price,
            "compareAtPrice": max_compare if is_sale else None,
            "isOnSale": is_sale,
            "discountPct": disc_pct,
            "available": any_avail,
            "variantsCount": len(variants),
            "imageUrl": first_img,
            "descriptionText": desc_text,
            "productUrl": product_url,
            "publishedAt": product.get("published_at"),
            "updatedAt": product.get("updated_at"),
            "scrapedAt": scraped_at,
        }]

    out: list[dict[str, Any]] = []
    for v in variants:
        if not isinstance(v, dict):
            continue
        price = to_float(v.get("price"))
        compare_at = to_float(v.get("compare_at_price"))
        is_sale = bool(price is not None and compare_at is not None and compare_at > price)
        disc_pct = round(((compare_at - price) / compare_at) * 100, 1) if is_sale and compare_at else None
        avail = bool(v.get("available", False))
        if only_in_stock and not avail:
            continue
        if only_on_sale and not is_sale:
            continue
        feat_img = v.get("featured_image")
        v_img = feat_img.get("src") if isinstance(feat_img, dict) else first_img
        out.append({
            "storeDomain": domain,
            "productId": product.get("id"),
            "handle": handle,
            "title": title,
            "vendor": vendor,
            "productType": ptype,
            "tags": tags,
            "variantId": v.get("id"),
            "variantTitle": v.get("title"),
            "option1": v.get("option1"),
            "option2": v.get("option2"),
            "option3": v.get("option3"),
            "sku": v.get("sku"),
            "price": price,
            "compareAtPrice": compare_at if is_sale else None,
            "isOnSale": is_sale,
            "discountPct": disc_pct,
            "available": avail,
            "grams": v.get("grams"),
            "imageUrl": v_img,
            "descriptionText": desc_text,
            "productUrl": f"{product_url}?variant={v.get('id')}" if v.get("id") else product_url,
            "publishedAt": product.get("published_at"),
            "updatedAt": v.get("updated_at") or product.get("updated_at"),
            "scrapedAt": scraped_at,
        })
    return out


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        raw_urls = inp.get("storeUrls") or []
        if isinstance(raw_urls, str):
            raw_urls = [u.strip() for u in raw_urls.split(",") if u.strip()]

        explicit_col = str(inp.get("collectionHandle") or "").strip()
        keyword_lc = str(inp.get("keywordFilter") or "").strip().lower()
        only_in_stock = bool(inp.get("onlyInStock", False))
        only_on_sale = bool(inp.get("onlyOnSale", False))
        flatten_variants = bool(inp.get("flattenVariants", True))
        max_per_store = max(1, int(inp.get("maxItemsPerStore") or 200))

        proxy_url: str | None = None
        proxy_cfg = inp.get("proxyConfiguration")
        if isinstance(proxy_cfg, dict) and (proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")):
            pc = await Actor.create_proxy_configuration(actor_proxy_input=proxy_cfg)
            if pc:
                proxy_url = await pc.new_url()

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "application/json",
        }

        total_pushed = 0
        stores_ok = 0
        stores_failed = 0
        limit_reached = False

        async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True, proxy=proxy_url) as client:
            for raw_url in raw_urls:
                if limit_reached:
                    break
                base_url, domain, col = parse_store_target(str(raw_url), explicit_col)
                if not base_url:
                    continue

                endpoint = f"{base_url}/collections/{col}/products.json" if col else f"{base_url}/products.json"
                Actor.log.info(f"Scanning Shopify storefront: {endpoint} (max={max_per_store})")

                store_pushed = 0
                page = 1
                store_had_ok = False
                while store_pushed < max_per_store and page <= 200:
                    if page > 1:
                        await asyncio.sleep(0.4)
                    resp = None
                    for attempt in range(4):
                        try:
                            r = await client.get(endpoint, params={"limit": 250, "page": page})
                            if r.status_code == 200:
                                resp = r
                                break
                            if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                                await asyncio.sleep((1.5 ** attempt) + 0.5)
                                continue
                            Actor.log.warning(f"{domain} page {page} returned HTTP {r.status_code}")
                            break
                        except (httpx.TimeoutException, httpx.TransportError) as exc:
                            if attempt < 3:
                                await asyncio.sleep((1.5 ** attempt) + 0.5)
                                continue
                            Actor.log.warning(f"{domain} page {page} network error: {exc}")
                            break

                    if resp is None:
                        break

                    try:
                        payload = resp.json()
                    except ValueError:
                        Actor.log.warning(f"{domain} returned non-JSON payload (may not be a public Shopify store).")
                        break

                    products = payload.get("products") or []
                    store_had_ok = True
                    if not products:
                        break

                    batch: list[dict[str, Any]] = []
                    for prod in products:
                        if not isinstance(prod, dict):
                            continue
                        if keyword_lc:
                            blob = " ".join([
                                str(prod.get("title") or ""),
                                str(prod.get("vendor") or ""),
                                str(prod.get("product_type") or ""),
                                " ".join(normalize_tags(prod.get("tags"))),
                            ]).lower()
                            if keyword_lc not in blob:
                                continue
                        recs = build_records(
                            prod, base_url, domain, flatten_variants, only_in_stock, only_on_sale, scraped_at
                        )
                        batch.extend(recs)

                    rem = max_per_store - store_pushed
                    batch = batch[:rem]
                    if batch:
                        charge_res = await Actor.push_data(batch, charged_event_name=PRODUCT_EVENT_NAME)
                        store_pushed += len(batch)
                        total_pushed += len(batch)
                        Actor.log.info(f"{domain} page {page}: pushed {len(batch)} items (store total: {store_pushed})")
                        if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                            Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                            limit_reached = True
                            break

                    if len(products) < 250:
                        break
                    page += 1

                if store_had_ok:
                    stores_ok += 1
                else:
                    stores_failed += 1

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "storesRequested": len(raw_urls),
                "storesSucceeded": stores_ok,
                "storesFailed": stores_failed,
                "totalItemsPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Stores OK={stores_ok}, Failed={stores_failed}, Total Items Pushed={total_pushed}.")
