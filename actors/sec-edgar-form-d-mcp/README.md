# SEC EDGAR Form D Funded Startups & VC Filings (MCP Ready)

Discover newly funded US startups, venture capital rounds, exact offering & sold dollar amounts, industry categories, headquarters locations, and executive officers directly from **official SEC EDGAR Form D & D/A XML filings**.

Runs on **128 MB RAM with zero browsers, zero API keys, and zero proxies** — engineered for VC sourcing, B2B agency outbound sales (targeting freshly funded startups), corporate development, n8n/Make alerts, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **Official SEC EDGAR EFTS + XML Parser:** Queries SEC's official full-text search index (`efts.sec.gov`) and parses each filing's structured `primary_doc.xml` directly — zero fragile HTML scraping.
- **Operating Startup Filter Built In:** Toggle `excludePooledFunds: true` (default) to automatically filter out hedge funds and VC fund vehicles so you get real operating startups raising equity/SAFE/debt capital.
- **Rich Deal Intelligence:** Extracts `totalOfferingUsd`, `totalSoldUsd`, `totalRemainingUsd`, `minimumInvestmentUsd`, `investorsCount`, `industryGroup`, `revenueRange`, `securityTypes`, `federalExemptions`, `dateOfFirstSale`, and `executives` (public corporate officers/directors listed on Form D).
- **Precision B2B Lead Filters:** Filter directly by `daysBack`, `newFilingsOnly`, `industryFilter` (e.g. `Technology`, `Biotechnology`, `Health Care`), `stateFilter` (`CA`, `NY`, `TX`), `minOfferingUsd`, and `minSoldUsd`.
- **Transparent Bundled Pricing:** **$15.00 per 1,000 enriched Form D filings** (`filing-result` event, platform usage included) — 80% cheaper than legacy `$80/1k` funding trackers.

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `daysBack` | `integer` | `14` | Calendar days back from today (`1`–`365`). |
| `newFilingsOnly` | `boolean` | `false` | `true` returns only initial Form `D` notices (new rounds) and skips `D/A` amendments. |
| `excludePooledFunds` | `boolean` | `true` | Exclude pooled investment funds / hedge funds to focus on operating startups. |
| `industryFilter` | `string` | `""` | Substring match on SEC `industryGroup` (e.g. `Technology`, `Biotechnology`, `Health Care`). |
| `stateFilter` | `string` | `""` | 2-letter US state filter on issuer HQ (`CA`, `NY`, `TX`, `MA`). |
| `minOfferingUsd` | `integer` | `0` | Minimum `totalOfferingUsd` in USD (e.g. `1000000`). |
| `minSoldUsd` | `integer` | `0` | Minimum `totalSoldUsd` already closed in USD. |
| `maxFilings` | `integer` | `50` | Maximum matched filings pushed (`1`–`2000`). |

### Example Input
```json
{
  "daysBack": 14,
  "newFilingsOnly": true,
  "excludePooledFunds": true,
  "industryFilter": "Technology",
  "stateFilter": "CA",
  "minOfferingUsd": 1000000,
  "maxFilings": 50
}
```

---

## Output Format & Sample Record

```json
{
  "cik": "0002091842",
  "accessionNumber": "0002091842-26-000001",
  "formType": "D",
  "isAmendment": false,
  "filingDate": "2026-12-01",
  "dateOfFirstSale": "2026-11-24",
  "entityName": "Acme AI Robotics, Inc.",
  "entityType": "Corporation",
  "jurisdictionOfInc": "DE",
  "yearOfInc": "2024",
  "industryGroup": "Other Technology",
  "isPooledInvestmentFund": false,
  "revenueRange": "Decline to Disclose",
  "totalOfferingUsd": 8500000,
  "totalSoldUsd": 6200000,
  "totalRemainingUsd": 2300000,
  "minimumInvestmentUsd": 25000,
  "investorsCount": 14,
  "securityTypes": ["Equity"],
  "federalExemptions": ["06b"],
  "city": "San Francisco",
  "state": "CA",
  "zipCode": "94107",
  "leadExecutive": "Jane Doe (Executive Officer, Director)",
  "executives": [
    { "name": "Jane Doe", "relationships": ["Executive Officer", "Director"] }
  ],
  "filingUrl": "https://www.sec.gov/Archives/edgar/data/2091842/000209184226000001/0002091842-26-000001-index.htm",
  "xmlUrl": "https://www.sec.gov/Archives/edgar/data/2091842/000209184226000001/primary_doc.xml",
  "scrapedAt": "2026-12-03T09:20:00+00:00"
}
```

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/sec-edgar-form-d-mcp` to Claude, Cursor, or OpenAI Agents:
> *"Find newly funded US Technology startups that filed an initial SEC Form D in the last 14 days raising at least $2M (`minOfferingUsd: 2000000`), exclude pooled funds, and rank the top 15 by amount sold with city, state, and executive officer."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/sec-edgar-form-d-mcp").call(run_input={
    "daysBack": 7,
    "newFilingsOnly": True,
    "excludePooledFunds": True,
    "industryFilter": "Technology",
    "maxFilings": 50,
})
for deal in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(deal["entityName"], deal["totalOfferingUsd"], deal["city"], deal["state"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 25 startups (daily VC / B2B lead radar) | `$0.015` / filing | **~$0.38** |
| 100 startups (weekly funding digest) | `$0.015` / filing | **~$1.50** |
| 1,000 startups (quarterly market export) | `$0.015` / filing | **~$15.00** |

---

## FAQ
- **Do I need an SEC API key?** No — SEC EDGAR Form D filings are public US federal records accessed directly with compliant rate-limiting.
- **How do I include VC / hedge funds too?** Set `excludePooledFunds: false`.
- **Is this compliant with data privacy rules?** Yes — extracts strictly public US SEC corporate securities filings published by `sec.gov`.
