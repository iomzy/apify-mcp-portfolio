# Clutch.co B2B Agencies, Rates & Reviews Scraper (MCP Ready)

Extract structured B2B agency listings from **Clutch.co** directory categories — including **clean direct agency website URLs** (decoded from `r.clutch.co/redirect` links with `utm_*` tracking parameters stripped), hourly rates, minimum project sizes, employee counts, verified client ratings, review counts, verification badges, and full service-focus percentage breakdowns.

Runs on **256 MB RAM using Rust TLS HTTP (`impit`) with zero headless browsers** — engineered for B2B lead enrichment, agency market benchmarking, n8n/Make CRM pipelines, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **256 MB HTTP Speed, Zero Playwright Bloat:** Uses `impit` browser-grade TLS fingerprinting + default Apify Proxy rotation with 5x automatic retries to extract 50–80+ agency cards per page in seconds.
- **Direct Website URL Decoding:** Automatically unwraps `r.clutch.co/redirect?u=...` links and strips `utm_*` parameters so you get clean, clickable agency domains ready for CRM and enrichment pipelines.
- **Full Service-Focus Breakdown:** Parses the entire Clutch service-focus chart (`data-tooltip-content`) — not just the top 3 visible labels — with exact percentage weights (e.g., `30% Search Engine Optimization`, `25% Pay Per Click`).
- **Organic vs. Sponsored Control:** Tags every agency with `isSponsored`, `listingType`, and `listPosition`, and lets you exclude sponsored placements with `includeSponsored: false`.
- **Built-In Lead Qualification Filters:** Filter directly by `verifiedOnly`, `minRating`, `minReviews`, and `locationFilter` before pushing items to your dataset.
- **Transparent Bundled Pricing:** **$4.50 per 1,000 agencies** (`agency-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `categoryUrls` | `string[]` | `["https://clutch.co/agencies/digital-marketing"]` | Clutch.co directory category URLs or shorthand slugs (e.g. `web-developers`, `it-services/artificial-intelligence`). |
| `maxAgenciesPerCategory` | `integer` | `50` | Maximum number of agencies to extract per category URL (`1`–`5000`). |
| `includeSponsored` | `boolean` | `true` | Include sponsored placements at the top of category pages. Set `false` for organic directory rankings only. |
| `verifiedOnly` | `boolean` | `false` | Return only agencies carrying a `Verified` or `Premier Verified` Clutch badge. |
| `minRating` | `number` | `0` | Optional minimum Clutch client rating (`0`–`5`, e.g. `4.5`). Set `0` to disable. |
| `minReviews` | `integer` | `0` | Optional minimum verified client review count (e.g. `10`). Set `0` to disable. |
| `locationFilter` | `string` | `""` | Optional case-insensitive substring filter on agency location (e.g. `New York`, `London`, `CA`). |
| `proxyConfiguration` | `object` | `useApifyProxy: true` | Apify Proxy settings (enabled by default for reliable Clutch.co access). |

### Example Input
```json
{
  "categoryUrls": [
    "https://clutch.co/agencies/digital-marketing",
    "it-services/artificial-intelligence"
  ],
  "maxAgenciesPerCategory": 50,
  "includeSponsored": false,
  "verifiedOnly": true,
  "minRating": 4.7,
  "minReviews": 10,
  "locationFilter": ""
}
```

---

## Output Format & Sample Record

Each item in the default dataset represents one B2B agency listing:

```json
{
  "clutchId": "25800",
  "companyName": "Ignite Visibility",
  "profileUrl": "https://clutch.co/profile/ignite-visibility",
  "websiteUrl": "https://ignitevisibility.com",
  "isSponsored": false,
  "listingType": "Directory",
  "listPosition": 1,
  "rating": 4.8,
  "reviewCount": 175,
  "verificationTier": "Premier Verified",
  "minProjectSize": "$1,000+",
  "hourlyRate": "$100 - $149 / hr",
  "employeeCount": "250 - 999",
  "location": "San Diego, CA",
  "topService": "Search Engine Optimization",
  "serviceFocus": [
    { "service": "Search Engine Optimization", "sharePct": 30 },
    { "service": "Pay Per Click", "sharePct": 25 },
    { "service": "Social Media Marketing", "sharePct": 20 }
  ],
  "reviewSummary": "Client praised measurable organic traffic growth and proactive communication.",
  "categoryUrl": "https://clutch.co/agencies/digital-marketing",
  "scrapedAt": "2026-12-07T14:00:00+00:00"
}
```

A compact `RUN_SUMMARY` record (`categoriesRequested`, `pagesFetched`, `blockedPages`, `totalAgenciesPushed`) is also written to the Key-Value Store on every run.

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/clutch-agencies-mcp-scraper` to Claude, Cursor, Windsurf, or OpenAI Agents:
> *"Find the top 30 Premier Verified AI development agencies on Clutch.co (`it-services/artificial-intelligence`) with at least a 4.8 rating and 15+ reviews, exclude sponsors, and compare their hourly rates, direct domains, and locations."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/clutch-agencies-mcp-scraper").call(run_input={
    "categoryUrls": ["https://clutch.co/it-services/artificial-intelligence"],
    "maxAgenciesPerCategory": 50,
    "includeSponsored": False,
    "verifiedOnly": True,
    "minRating": 4.7,
})
for agency in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(agency["companyName"], agency["hourlyRate"], agency["websiteUrl"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included** (no extra CU surcharges):

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 50 agencies (MCP shortlist / niche scan) | `$0.0045` / agency | **~$0.23** |
| 250 agencies (qualified B2B lead list) | `$0.0045` / agency | **~$1.13** |
| 1,000 agencies (full category benchmark) | `$0.0045` / agency | **~$4.50** |

---

## FAQ
- **Why are direct website URLs cleaner than raw Clutch links?** Clutch wraps outbound agency links through `r.clutch.co/redirect` with UTM tracking query strings. This Actor decodes the real target URL and removes `utm_*` parameters automatically.
- **Can I pass short category slugs instead of full URLs?** Yes — both `"https://clutch.co/web-developers"` and `"web-developers"` work seamlessly.
- **Does this collect personal emails or individual PII?** No — strictly public B2B company directory listings, agency rates, and aggregated public client ratings.
