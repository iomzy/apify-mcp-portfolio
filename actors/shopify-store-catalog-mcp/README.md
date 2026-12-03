# Shopify Store Catalog, Variants & Price Monitor (MCP Ready)

Extract complete product catalogs, SKU prices, compare-at discounts, variant options (`option1`/`option2`/`option3`), live stock availability, and clean descriptions from **any public Shopify storefront** via direct `/products.json` HTTP pagination.

Runs on **128 MB RAM with zero headless browsers and zero required proxies** — built for e-commerce price intelligence, Matrixify-ready spreadsheet exports, n8n/Google Sheets price monitors, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **128 MB Direct JSON Speed:** Fetches up to 250 products per HTTP request with zero Playwright bloat — dramatically faster and cheaper than browser-based Shopify scrapers.
- **Matrixify-Ready Flat Variant Output:** Keep `flattenVariants: true` for clean 1-row-per-SKU tables (`sku`, `option1`, `option2`, `option3`, `price`, `compareAtPrice`, `discountPct`, `available`, `grams`), or toggle `false` for 1 summary row per parent product.
- **Built-In Sale & Inventory Filters:** Filter directly by `onlyInStock: true`, `onlyOnSale: true`, `keywordFilter`, or `collectionHandle` for fast competitor price-drop alerts.
- **Collection URL Auto-Detection:** Pass either a store root (`https://www.allbirds.com`) or a specific collection URL (`https://store.com/collections/sale`).
- **Predictable Bundled Pricing:** **$0.75 per 1,000 products/variants** (`product-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `storeUrls` | `string[]` | `["https://www.allbirds.com"]` | Public Shopify storefront root URLs or collection URLs. |
| `collectionHandle` | `string` | `""` | Optional Shopify collection handle (e.g. `sale`, `mens-shoes`) to query `/collections/{handle}/products.json`. |
| `keywordFilter` | `string` | `""` | Case-insensitive keyword matched against `title`, `vendor`, `product_type`, and `tags`. |
| `onlyInStock` | `boolean` | `false` | Emit only products/variants where `available == true`. |
| `onlyOnSale` | `boolean` | `false` | Emit only discounted items where `compare_at_price > price`. |
| `flattenVariants` | `boolean` | `true` | `true` emits 1 row per variant SKU; `false` emits 1 summary row per parent product. |
| `maxItemsPerStore` | `integer` | `200` | Maximum items pushed per store (`1`–`50000`). |
| `proxyConfiguration` | `object` | `useApifyProxy: false` | Optional proxy config (most Shopify `/products.json` endpoints work directly). |

### Example Input
```json
{
  "storeUrls": ["https://www.allbirds.com"],
  "keywordFilter": "",
  "onlyInStock": true,
  "onlyOnSale": false,
  "flattenVariants": true,
  "maxItemsPerStore": 200
}
```

---

## Output Format & Sample Record

```json
{
  "storeDomain": "www.allbirds.com",
  "productId": 6814921048144,
  "handle": "mens-wool-runners",
  "title": "Men's Wool Runner - Natural Grey",
  "vendor": "Allbirds",
  "productType": "Shoes",
  "tags": ["wool", "runner", "mens"],
  "variantId": 40128491028560,
  "variantTitle": "10",
  "option1": "10",
  "option2": null,
  "option3": null,
  "sku": "A10012M100",
  "price": 98.0,
  "compareAtPrice": 110.0,
  "isOnSale": true,
  "discountPct": 10.9,
  "available": true,
  "grams": 540,
  "imageUrl": "https://cdn.shopify.com/s/files/...",
  "descriptionText": "Soft, cozy merino wool everyday sneaker...",
  "productUrl": "https://www.allbirds.com/products/mens-wool-runners?variant=40128491028560",
  "publishedAt": "2025-09-12T14:00:00-07:00",
  "updatedAt": "2026-12-01T08:15:00-08:00",
  "scrapedAt": "2026-12-03T00:00:00+00:00"
}
```

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/shopify-store-catalog-mcp` to Claude, Cursor, or OpenAI Agents:
> *"Pull all currently on-sale, in-stock SKUs from `https://www.allbirds.com`, rank the top 15 by `discountPct`, and output a markdown table with SKU, price, compare-at price, and product link."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/shopify-store-catalog-mcp").call(run_input={
    "storeUrls": ["https://www.allbirds.com"],
    "onlyInStock": True,
    "maxItemsPerStore": 100,
})
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item["sku"], item["title"], item["price"], item["discountPct"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 200 variants (single store check / MCP) | `$0.00075` / item | **~$0.15** |
| 1,000 variants (daily catalog monitor) | `$0.00075` / item | **~$0.75** |
| 10,000 variants (multi-brand benchmark) | `$0.00075` / item | **~$7.50** |

---

## FAQ
- **Does this work on every Shopify store?** It works on any Shopify storefront with public `/products.json` enabled (the vast majority of Shopify stores). Password-protected or custom headless storefronts without `/products.json` are skipped cleanly.
- **Does this collect customer or personal data?** No — strictly public merchant product catalogs, SKUs, and commercial pricing.
