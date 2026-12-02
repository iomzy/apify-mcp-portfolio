# ImportYeti Importers & Suppliers Scraper (MCP Ready)

Extract public US customs sea-shipment histories, verified overseas supplier tables, HS/HTS product categories, estimated shipping spend, and recent Bills of Lading directly from **ImportYeti** (`importyeti.com/company/{slug}`).

Built on **fast Rust TLS HTTP (`impit`) + Next.js RSC payload extraction at 256 MB RAM** — zero headless browser bloat, built for e-commerce product sourcing, B2B supply-chain due diligence, freight sales intelligence, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **256 MB RAM, Zero Browser Bloat:** Parses ImportYeti's embedded Next.js RSC company payload directly over HTTP — faster and cheaper than heavy Playwright scrapers.
- **Complete Supplier Relationships:** Extracts up to 50 overseas manufacturers/suppliers per importer with `country`, `address`, `shipments12m`, `totalShipments`, and `shipmentPct` share.
- **HS/HTS Product Breakdown + Bills of Lading:** Returns top HS codes (`hsCode`, `description`, `shipments`, `weightKg`, `teu`) alongside recent Bills of Lading (`bolNumber`, `masterBol`, `date`, `supplierName`).
- **Transparent Bundled Pricing:** **$4.99 per 1,000 importer profiles** (`company-result` event, platform usage included) — nearly 30% cheaper than legacy `$6.99/1k` scrapers.

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `companySlugs` | `string[]` | `["apple", "nike"]` | ImportYeti company slugs (e.g. `apple`, `nike`, `patagonia`) or full ImportYeti URLs (`https://www.importyeti.com/company/apple`). |
| `maxSuppliersPerCompany` | `integer` | `25` | Max overseas supplier entries returned per company (`0`–`50`). |
| `maxRecentBols` | `integer` | `10` | Max recent sea-shipment Bills of Lading returned per company (`0`–`50`). |
| `maxHsCodes` | `integer` | `10` | Max top HS/HTS product codes returned per company (`0`–`25`). |
| `proxyConfiguration` | `object` | `useApifyProxy: true` | Apify Proxy configuration (recommended for batch runs). |

### Example Input
```json
{
  "companySlugs": ["apple", "nike", "patagonia"],
  "maxSuppliersPerCompany": 25,
  "maxRecentBols": 10,
  "maxHsCodes": 10
}
```

---

## Output Format & Sample Record

```json
{
  "companySlug": "nike",
  "companyName": "Nike Inc",
  "alsoKnownAs": ["NIKE USA INC"],
  "address": "One Bowerman Dr, Beaverton, OR 97005",
  "country": "United States",
  "countryCode": "US",
  "website": "https://www.nike.com",
  "totalShipments": 128450,
  "shipments12m": 14210,
  "estTotalShippingCostUsd": 84250000.0,
  "topSupplierName": "Chang Shin Vietnam Co Ltd",
  "topSupplierCountry": "Vietnam",
  "suppliersCount": 25,
  "suppliers": [
    {
      "name": "Chang Shin Vietnam Co Ltd",
      "country": "Vietnam",
      "countryCode": "VN",
      "location": "Dong Nai",
      "shipments12m": 1820,
      "totalShipments": 19450,
      "shipmentPct": 15.1
    }
  ],
  "topHsCodes": [
    {
      "hsCode": "640411",
      "description": "Sports footwear with outer soles of rubber or plastics",
      "shipments": 41200,
      "weightKg": 92400000,
      "teu": 18400
    }
  ],
  "recentBols": [
    {
      "date": "2026-11-18",
      "bolNumber": "MAEU248910231",
      "supplierName": "Chang Shin Vietnam Co Ltd",
      "supplierCountry": "Vietnam"
    }
  ],
  "sourceUrl": "https://www.importyeti.com/company/nike",
  "scrapedAt": "2026-12-02T11:25:00+00:00"
}
```

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
> *"Look up `patagonia` and `allbirds` on ImportYeti, compare their top 5 overseas manufacturing countries by shipment share, and list their top HS product codes."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/importyeti-suppliers-mcp").call(run_input={
    "companySlugs": ["apple", "nike"],
    "maxSuppliersPerCompany": 15,
})
for profile in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(profile["companyName"], profile["totalShipments"], profile["topSupplierName"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 10 companies (competitor research / MCP) | `$0.00499` / profile | **~$0.05** |
| 100 companies (brand sourcing list) | `$0.00499` / profile | **~$0.50** |
| 1,000 companies (full market enrichment) | `$0.00499` / profile | **~$4.99** |

---

## FAQ
- **Can I pass full ImportYeti URLs instead of slugs?** Yes — both `"nike"` and `"https://www.importyeti.com/company/nike"` work seamlessly (including automatic HTTP 308 redirect resolution).
- **Is this public commercial data only?** Yes — strictly public US CBP ocean freight Bill of Lading records published on ImportYeti.
