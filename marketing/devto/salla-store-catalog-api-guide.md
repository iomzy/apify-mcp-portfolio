---
title: How to Extract Salla Saudi Storefront Catalogs & Live SAR Prices via api.salla.dev (No Selenium)
published: false
description: Scrape public product catalogs, SKUs, SAR prices, discounts, and live stock status from Saudi Salla e-commerce stores using pure HTTP/JSON—zero browsers or proxies required.
tags: python, ecommerce, webscraping, api
---

**Salla** powers tens of thousands of Saudi and GCC D2C e-commerce brands (perfumes, fashion, electronics, coffee, health & beauty). If you've tried building a price monitor or competitor catalog tracker for Salla storefronts using Playwright or Selenium, you've probably noticed how slow and brittle scraping dynamic Arabic storefront themes can be.

There is a much cleaner pattern: **every public Salla storefront loads its catalog from Salla's Storefront REST API (`https://api.salla.dev/store/v1/products`)**, authenticated purely by a single public `Store-Identifier` header embedded in the storefront's HTML.

Here is how the 2-step HTTP/JSON workflow works in Python.

---

## Step 1: Resolve the Public `Store-Identifier` from Storefront HTML

Fetch the merchant's homepage once and inspect the HTML for the numeric Salla store ID (usually present in `cdn.files.salla.network/theme/{store_id}/...`, `store.id`, or Salla meta tags):

```python
import re
import httpx

STORE_URL = "https://sa.aldakheeloud.com/ar"

html = httpx.get(STORE_URL, follow_redirects=True, timeout=20.0).text

match = (
    re.search(r"cdn\.files\.salla\.network/(?:theme|store)/(\d+)", html)
    or re.search(r'"store_id"\s*:\s*(\d+)', html)
    or re.search(r"Store-Identifier[\"']?\s*[:=]\s*[\"']?(\d+)", html, re.I)
)
store_id = match.group(1) if match else None
print("Discovered Store-Identifier:", store_id)
```

---

## Step 2: Query `api.salla.dev/store/v1/products` with Cursor Pagination

Once you have `store_id`, you can pull structured product JSON directly — including `sku`, `gtin`, `price`, `regular_price`, `sale_price`, `currency` (`SAR`), `is_available`, `is_out_of_stock`, `quantity`, `brand`, `category`, and `rating`:

```python
headers = {
    "Store-Identifier": store_id,
    "Accept": "application/json",
    "Accept-Language": "ar",
}

params = {"per_page": 50}
products = []

with httpx.Client(headers=headers, timeout=25.0) as client:
    url = "https://api.salla.dev/store/v1/products"
    while url and len(products) < 200:
        r = client.get(url, params=params)
        r.raise_for_status()
        body = r.json()
        products.extend(body.get("data") or [])
        cursor = body.get("cursor") or {}
        url = cursor.get("next")
        params = None  # next cursor URL already carries query params

for p in products[:5]:
    print(p.get("sku"), p.get("name"), p.get("price"), p.get("currency"), "in_stock=", p.get("is_available"))
```

### Why This Beats Browser Scraping
1. **10x–30x faster:** No rendering heavy themes, fonts, or third-party analytics pixels.
2. **60+ clean commercial fields per SKU:** Exact numeric `regular_price` vs `sale_price`, `discount_ends`, `is_out_of_stock`, and `gtin`/`mpn` barcodes directly from JSON.
3. **Runs on 128 MB RAM:** Ideal for scheduled daily price-drop monitors in n8n, Google Sheets, or Airtable.

---

## Ready-to-Run Hosted API & MCP Tool

If you want multi-store extraction, automatic `Store-Identifier` + category discovery, retry/backoff handling, and direct **MCP** integration for AI agents without hosting anything yourself, I published this exact pipeline on Apify Store:

- **Apify Store:** [Salla Saudi Store Catalog & Price Monitor (MCP Ready)](https://apify.com/iomz/salla-store-catalog-mcp)
- **Pricing:** Pay-Per-Event at `$1.50 / 1,000 products` (platform compute bundled — tracking 500 competitor SKUs daily costs `~$0.75`).

### Quick Python Example
```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("iomz/salla-store-catalog-mcp").call(run_input={
    "storeUrls": ["https://sa.aldakheeloud.com"],
    "maxProductsPerStore": 250,
})
items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
```

### Pair with GCC Procurement Data
If you also automate Saudi B2B/B2G workflows, check out the companion [Etimad Saudi Tenders Scraper (MCP Ready)](https://apify.com/iomz/etimad-saudi-tenders-mcp) for live public Saudi government RFPs via direct JSON.
