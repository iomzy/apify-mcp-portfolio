# UK Contracts Finder & Find a Tender OCDS Scraper (MCP Ready)

Extract live United Kingdom public procurement notices, RFPs, contract values (GBP), CPV classifications, submission deadlines, and awarded suppliers from **BOTH official UK Government OCDS JSON APIs** in a single unified schema:
- **UK Contracts Finder** (`contractsfinder.service.gov.uk`) — lower-value UK public sector opportunities (£12k+)
- **UK Find a Tender (FTS)** (`find-tender.service.gov.uk`) — high-value UK public tenders (£138k+)

Runs on **128 MB RAM with zero browsers, zero API keys, and zero proxies** — built for UK B2G capture teams, procurement consultancies, n8n/Make bid alerts, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **Two Official UK Portals in One Unified OCDS Schema:** Query Contracts Finder, Find a Tender, or both together with identical normalized columns (`ocid`, `stage`, `title`, `buyerName`, `valueAmount`, `cpvCode`, `submissionDeadline`, `awardedSuppliers`, `noticeUrl`).
- **Rolling Date Window by Default:** Automatically pulls notices published or updated in the last `daysBack` calendar days (default `14`) with cursor pagination.
- **Built-In Bid Qualification Filters:** Filter by `stages` (`planning`, `tender`, `award`), `keywordFilter`, `cpvPrefix` (e.g. `72` IT services, `48` software, `45` construction), and `minValueGbp`.
- **Transparent Bundled Pricing:** **$4.50 per 1,000 notices** (`tender-result` event, platform usage included) — faster and cheaper than legacy `$5.00–$7.30/1k` scrapers.

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `sources` | `string[]` | `["contracts_finder", "find_a_tender"]` | Portals to query (`contracts_finder`, `find_a_tender`). |
| `daysBack` | `integer` | `14` | Calendar days back from today (`1`–`365`). |
| `stages` | `string[]` | `[]` | Optional OCDS stage filter: `planning`, `tender`, `award`. |
| `keywordFilter` | `string` | `""` | Case-insensitive keyword matched against title, description, or buyer name. |
| `cpvPrefix` | `string` | `""` | CPV code prefix filter (e.g. `72`, `48`, `45`, `33`). |
| `minValueGbp` | `integer` | `0` | Minimum contract value in GBP (`0` includes undisclosed values). |
| `maxTenders` | `integer` | `100` | Maximum notices extracted across selected portals (`1`–`5000`). |

### Example Input
```json
{
  "sources": ["contracts_finder", "find_a_tender"],
  "daysBack": 14,
  "stages": ["tender"],
  "keywordFilter": "cloud",
  "cpvPrefix": "72",
  "minValueGbp": 50000,
  "maxTenders": 100
}
```

---

## Output Format & Sample Record

```json
{
  "source": "find_a_tender",
  "ocid": "ocds-h6vhtk-04e7a8",
  "noticeId": "2026-041982",
  "publishedDate": "2026-12-01T10:15:00Z",
  "stage": "tender",
  "tags": ["tender"],
  "tenderStatus": "active",
  "title": "Cloud Hosting & Managed Cyber Security Operations Platform",
  "description": "Procurement of 24/7 managed SOC and cloud infrastructure hosting services...",
  "buyerName": "Crown Commercial Service",
  "buyerRegion": "Liverpool, North West, L3 9PP",
  "valueAmount": 1250000.0,
  "valueCurrency": "GBP",
  "cpvCode": "72000000",
  "cpvDescription": "IT services: consulting, software development, Internet and support",
  "allCpvCodes": ["72000000", "72222300"],
  "procurementMethod": "open",
  "mainProcurementCategory": "services",
  "submissionDeadline": "2027-01-12T12:00:00Z",
  "contractStartDate": "2027-03-01T00:00:00Z",
  "contractEndDate": "2030-02-28T00:00:00Z",
  "awardedSuppliers": [],
  "noticeUrl": "https://www.find-tender.service.gov.uk/Notice/2026-041982",
  "scrapedAt": "2026-12-03T09:25:00+00:00"
}
```

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/uk-gov-tenders-mcp` to Claude, Cursor, or OpenAI Agents:
> *"Find active UK public sector IT tenders (`cpvPrefix: 72`, `stages: ["tender"]`) published in the last 14 days across both Contracts Finder and Find a Tender with estimated value over £100,000, and rank them by submission deadline."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/uk-gov-tenders-mcp").call(run_input={
    "sources": ["contracts_finder", "find_a_tender"],
    "daysBack": 7,
    "cpvPrefix": "72",
    "maxTenders": 50,
})
for notice in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(notice["source"], notice["buyerName"], notice["valueAmount"], notice["title"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 50 notices (daily UK bid monitor) | `$0.0045` / notice | **~$0.23** |
| 250 notices (weekly CPV sector sweep) | `$0.0045` / notice | **~$1.13** |
| 1,000 notices (full UK market export) | `$0.0045` / notice | **~$4.50** |

---

## FAQ
- **Do I need a UK Government API key?** No — both Contracts Finder and Find a Tender expose official public OCDS JSON endpoints.
- **How do I track recently awarded UK contracts and winning suppliers?** Set `stages: ["award"]` and read the `awardedSuppliers` array.
- **Is this compliant with UK GDPR / data protection?** Yes — strictly public UK government procurement notices and corporate contracting records.
