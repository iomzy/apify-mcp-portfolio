# TED Europa EU Tenders & Procurement API Scraper (MCP Ready)

Extract official European Union public procurement notices, CPV categories, contracting authorities, contract natures, and submission deadlines directly from **TED Europa's official v3 Search API** (`api.ted.europa.eu/v3/notices/search`).

Unlike HTML/browser scrapers that get blocked by TED's **HTTP 405 AWS WAF CAPTCHA** on `ted.europa.eu`, this Actor queries the official REST JSON API directly on **128 MB RAM with zero proxies** — built for European B2G sales teams, tender-intelligence pipelines, n8n/Make workflows, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **Bypasses AWS WAF UI Blocks Cleanly:** Calls the official `POST https://api.ted.europa.eu/v3/notices/search` endpoint using `ITERATION` cursor pagination — zero headless browsers, zero CAPTCHAs, sub-second pages.
- **Rolling Freshness by Default:** Leave `publishedAfter` blank to automatically query the **last 30 days** of EU procurement notices (no stale hardcoded dates).
- **Multilingual Normalization:** Automatically resolves multilingual `notice-title`, `buyer-name`, and document links (`HTML`, `XML`, `PDF`) into your `preferredLanguage` (`eng`, `deu`, `fra`, `spa`, etc.) with clean automatic fallback.
- **Expert Query Support:** Combine CPV codes and ISO-3 countries with zero syntax effort, or pass any raw TED v3 `expertQuery` for advanced procurement filters.
- **Predictable Bundled Pricing:** **$1.50 per 1,000 notices** (`tender-result` event, platform compute included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `cpvCodes` | `string[]` | `["72000000"]` | EU Common Procurement Vocabulary codes (e.g. `72000000` IT services, `45000000` construction, `33000000` medical equipment). Joined with `OR`. |
| `countries` | `string[]` | `[]` | ISO 3166-1 alpha-3 buyer country codes (`DEU`, `FRA`, `NLD`, `ESP`, `ITA`, `BEL`, `POL`, etc.). Leave empty for all EU/EEA countries. |
| `publishedAfter` | `string` | `""` | Optional `YYYYMMDD` start date (e.g. `20261101`). Leave empty to automatically search the last 30 days. |
| `expertQuery` | `string` | `""` | Optional raw TED v3 expert query (overrides `cpvCodes`, `countries`, and `publishedAfter`). |
| `preferredLanguage` | `string` | `"eng"` | 3-letter ISO language code prioritized when extracting multilingual titles and buyer names. |
| `maxResults` | `integer` | `100` | Maximum number of notices to retrieve (`1`–`10000`). |

### Example Input
```json
{
  "cpvCodes": ["72000000", "48000000"],
  "countries": ["DEU", "NLD", "FRA"],
  "publishedAfter": "",
  "preferredLanguage": "eng",
  "maxResults": 100
}
```

---

## Output Format & Sample Record

Each item in the default dataset represents one official EU procurement notice:

```json
{
  "publicationNumber": "741822-2026",
  "publicationDate": "2026-11-28+01:00",
  "noticeType": "cn-standard",
  "title": "Germany: Cloud infrastructure modernization and managed DevOps services",
  "buyerName": "ITDZ Berlin — Informationstechnikzentrum Berlin",
  "buyerCountries": ["DEU"],
  "cpvCodes": ["72000000", "72222300"],
  "contractNature": ["services"],
  "submissionDeadlines": ["2027-01-14T12:00:00+01:00"],
  "noticeUrl": "https://ted.europa.eu/en/notice/-/detail/741822-2026",
  "xmlUrl": "https://ted.europa.eu/en/notice/741822-2026/xml",
  "pdfUrl": "https://ted.europa.eu/en/notice/741822-2026/pdf",
  "scrapedAt": "2026-12-02T11:20:00+00:00"
}
```

A compact `RUN_SUMMARY` JSON record (containing `query`, `totalAvailable`, and `totalNoticesPushed`) is also written to the Key-Value Store on every run.

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/ted-europa-tenders-mcp` to Claude, Cursor, Windsurf, or OpenAI Agents:
> *"Find the 25 most recent EU public IT services tenders (CPV `72000000`) from Germany (`DEU`) and the Netherlands (`NLD`), summarize the buyers and submission deadlines, and list the direct TED PDF links."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/ted-europa-tenders-mcp").call(run_input={
    "cpvCodes": ["72000000"],
    "countries": ["DEU", "FRA"],
    "maxResults": 50,
})
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item["publicationNumber"], item["buyerName"], item["title"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included** (no extra CU or proxy surcharges):

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 50 notices (daily alert / MCP call) | `$0.0015` / notice | **~$0.075** |
| 500 notices (weekly CPV monitor) | `$0.0015` / notice | **~$0.75** |
| 1,000 notices (full EU sector sweep) | `$0.0015` / notice | **~$1.50** |

---

## FAQ
- **Do I need proxies or an API key?** No. TED Europa's v3 Search API is publicly accessible without authentication or proxies.
- **Is this compliant with EU & Egypt PDPL data rules?** Yes. This Actor extracts strictly public government procurement records published by EU contracting authorities — zero personal data scraping.
- **How do I filter by custom fields (e.g. estimated value or notice type)?** Pass any valid TED v3 syntax in `expertQuery`, such as `classification-cpv = 72000000 AND notice-type = cn-standard AND publication-date >= 20261101`.
