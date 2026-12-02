# Salla Saudi Store Catalog & Price Monitor (MCP Ready)

Extract complete product catalogs, live SAR prices, regular vs. sale discounts, SKUs, GTINs, brand/category taxonomies, ratings, and stock availability from any **Saudi / GCC Salla e-commerce storefront**.

Runs on **128 MB RAM with zero browsers and zero proxies** by automatically resolving each merchant's `Store-Identifier` and querying **`api.salla.dev/store/v1/products`** directly — built for Saudi D2C brands, e-commerce price intelligence, n8n/Google Sheets trackers, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **Direct `api.salla.dev` JSON API:** Skips slow browser rendering and extracts clean numeric prices, discount flags, SKUs, and live inventory status directly from Salla's storefront API.
- **Auto `Store-Identifier` Discovery:** Paste any Salla merchant domain (e.g. `https://sa.aldakheeloud.com/ar`) and the Actor resolves its numeric `Store-Identifier` automatically — or pass `storeIdentifiers` directly to skip HTML lookup altogether.
- **Built-In E-Commerce Filters:** Filter directly by `categoryId`, `onlyInStock: true`, or `onlyOnSale: true` for fast price-drop alerts.
- **Transparent Bundled Pricing:** **$1.50 per 1,000 products** (`product-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `storeUrls` | `string[]` | `["https://sa.aldakheeloud.com/ar"]` | One or more Salla storefront URLs. |
| `storeIdentifiers` | `string[]` | `[]` | Optional numeric Salla `Store-Identifier` IDs (e.g. `1517141131`) to query `api.salla.dev` directly without fetching HTML. |
| `categoryId` | `string` | `""` | Optional Salla category ID to restrict extraction to a single category. |
| `onlyInStock` | `boolean` | `false` | Return only currently available / in-stock SKUs. |
| `onlyOnSale` | `boolean` | `false` | Return only currently discounted / on-sale SKUs. |
| `maxProductsPerStore` | `integer` | `100` | Maximum number of products to extract per store (`1`–`10000`). |
| `proxyConfiguration` | `object` | `useApifyProxy: false` | Optional proxy config (`api.salla.dev` works directly without proxies). |

### Example Input
```json
{
  "storeUrls": ["https://sa.aldakheeloud.com/ar"],
  "onlyInStock": true,
  "onlyOnSale": false,
  "maxProductsPerStore": 250
}
```

---

## Output Format & Sample Record

```json
{
  "storeDomain": "sa.aldakheeloud.com",
  "storeId": "1517141131",
  "productId": 192837465,
  "sku": "DK-OUD-100ML",
  "gtin": "6281000123456",
  "name": "عود ملكي فاخر 100 مل",
  "brand": "الدخيل للعود",
  "category": "العطور الشرقية",
  "price": 195.0,
  "regularPrice": 260.0,
  "salePrice": 195.0,
  "currency": "SAR",
  "isOnSale": true,
  "isAvailable": true,
  "isOutOfStock": false,
  "quantity": 42,
  "rating": 4.9,
  "productUrl": "https://sa.aldakheeloud.com/ar/...",
  "scrapedAt": "2026-12-02T11:25:00+00:00"
}
```

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
> *"Extract all on-sale, in-stock products from `https://sa.aldakheeloud.com/ar`, sort them by discount percentage in SAR, and list the top 10 deals with SKUs and URLs."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/salla-store-catalog-mcp").call(run_input={
    "storeUrls": ["https://sa.aldakheeloud.com/ar"],
    "onlyInStock": True,
    "maxProductsPerStore": 200,
})
for prod in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(prod["sku"], prod["name"], prod["price"], prod["currency"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 100 SKUs (store snapshot / MCP) | `$0.0015` / product | **~$0.15** |
| 500 SKUs (daily competitor price tracker) | `$0.0015` / product | **~$0.75** |
| 1,000 SKUs (multi-store catalog export) | `$0.0015` / product | **~$1.50** |

---

## FAQ
- **Does it work on custom merchant domains (not just `salla.sa`)?** Yes — any merchant powered by Salla (custom `.com` / `.sa` domains or `salla.sa/{store}`) is supported automatically.
- **Does this collect customer or personal data?** No — strictly public merchant catalog & commercial SKU pricing data.
