# SAM.gov Federal Contracts, RFPs & Awards Scraper (MCP Ready)

Extract active US federal contract opportunities, solicitations, presolicitations, sources sought notices, and contract awards directly from **SAM.gov's public HAL+JSON search API** (`sam.gov/api/prod/sgs/v1/search/`).

Runs on **128 MB RAM with zero browsers, zero SAM.gov API keys, and zero required proxies** — engineered for GovCon capture teams, automated RFP pipelines, n8n/Make alerts, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **No SAM.gov API Key Required:** Queries SAM.gov's public search endpoint directly — no registration delays, no headless browser flakiness, and sub-second responses.
- **Normalized Federal Agency Hierarchy:** Automatically splits `organizationHierarchy` into clean, filterable `department`, `subTier`, `office`, and `officeLocation` columns.
- **Clean Plain-Text Descriptions:** Strips raw HTML entities and tags from solicitation descriptions into clean `descriptionText` ready for LLM qualification and CRM ingestion.
- **Awardee Tracking Built In:** Captures `awardeeName` and `awardeeUei` (`ueiSAM`) for award notices (`noticeType: "a"`).
- **Predictable Bundled Pricing:** **$1.50 per 1,000 opportunities** (`contract-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `keyword` | `string` | `"software"` | Search query across SAM.gov opportunities (e.g. `cybersecurity`, `cloud`, `AI`, `logistics`). Leave empty for all matching opportunities. |
| `activeOnly` | `boolean` | `true` | Return only currently active federal contract opportunities. |
| `noticeType` | `string` | `""` | Optional SAM.gov notice type code: `o` (Solicitation), `p` (Presolicitation), `k` (Combined Synopsis/Solicitation), `r` (Sources Sought), `a` (Award Notice). Leave empty for all types. |
| `sortBy` | `string` | `"-modifiedDate"` | API sort order: `-modifiedDate`, `-publishDate`, `responseDate`, or `-relevance`. |
| `maxResults` | `integer` | `100` | Maximum number of opportunities to extract (`1`–`10000`). |

### Example Input
```json
{
  "keyword": "cybersecurity",
  "activeOnly": true,
  "noticeType": "o",
  "sortBy": "-modifiedDate",
  "maxResults": 100
}
```

---

## Output Format & Sample Record

Each dataset item represents one US federal contract notice:

```json
{
  "noticeId": "9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d",
  "solicitationNumber": "W52P1J-26-R-0142",
  "title": "Enterprise Zero-Trust Cybersecurity Engineering Support Services",
  "noticeTypeCode": "o",
  "noticeType": "Solicitation",
  "isActive": true,
  "isCanceled": false,
  "publishDate": "2026-11-26T14:32:00-05:00",
  "modifiedDate": "2026-11-29T09:15:00-05:00",
  "responseDate": "2026-12-18T17:00:00-05:00",
  "responseTimeZone": "America/New_York",
  "department": "DEPT OF DEFENSE",
  "subTier": "DEPT OF THE ARMY",
  "office": "W6QK ACC-RI",
  "officeLocation": "ROCK ISLAND, IL, USA",
  "awardeeName": null,
  "awardeeUei": null,
  "descriptionText": "The Army Contracting Command seeks qualified contractors for zero-trust architecture modernization...",
  "samUrl": "https://sam.gov/opp/9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d/view",
  "scrapedAt": "2026-12-02T11:20:00+00:00"
}
```

A `RUN_SUMMARY` record (`keyword`, `activeOnly`, `totalAvailable`, `totalContractsPushed`) is also saved to the Key-Value Store.

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/sam-gov-contracts-mcp` to Claude, Cursor, or OpenAI Agents:
> *"Pull the 30 most recently modified active US federal solicitations (`noticeType: o`) matching `cloud security`, group them by Department, and flag any with response deadlines in the next 14 days."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/sam-gov-contracts-mcp").call(run_input={
    "keyword": "software",
    "activeOnly": True,
    "noticeType": "k",
    "maxResults": 50,
})
for opp in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(opp["solicitationNumber"], opp["department"], opp["title"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 50 opportunities (daily GovCon digest) | `$0.0015` / opp | **~$0.075** |
| 500 opportunities (weekly capture sweep) | `$0.0015` / opp | **~$0.75** |
| 1,000 opportunities (historical/award export) | `$0.0015` / opp | **~$1.50** |

---

## FAQ
- **Do I need a SAM.gov account or API key?** No — the Actor queries SAM.gov's public search API directly.
- **How do I pull Award Notices only?** Set `noticeType` to `"a"` (and optionally `activeOnly: false` to include historical awards).
- **Does this collect personal information?** No — strictly public US federal procurement notices and corporate UEI award records.
