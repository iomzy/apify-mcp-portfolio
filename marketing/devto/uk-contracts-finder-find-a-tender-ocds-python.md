---
title: How to Query Both UK Government Tender APIs (Contracts Finder & Find a Tender) in Unified OCDS JSON
published: false
description: Stop scraping UK procurement HTML pages. Both UK Contracts Finder and Find a Tender expose official, free Open Contracting Data Standard (OCDS) JSON APIs—here is how to query and normalize both in Python.
tags: python, api, govtech, automation
---

If you track United Kingdom public sector tenders for B2G sales, consulting, or construction bidding, you actually need to watch **two separate government portals**:

1. **UK Contracts Finder** (`contractsfinder.service.gov.uk`) — lower-value UK public sector opportunities (typically £12,000+)
2. **UK Find a Tender (FTS)** (`find-tender.service.gov.uk`) — high-value UK public procurement notices (typically £138,000+)

The best part? **Both portals expose free, unauthenticated Open Contracting Data Standard (OCDS) JSON APIs.** No headless browser, no proxies, and no API key required.

---

## 1. The Two Official OCDS Endpoints

Both endpoints support rolling ISO-8601 date filters and return `links.next` cursor URLs for clean pagination:

```python
import datetime
import httpx

since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%dT00:00:00Z")

# 1. UK Contracts Finder OCDS Search
cf_resp = httpx.get(
    "https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search",
    params={"publishedFrom": since, "size": 50},
    timeout=30.0,
)
cf_releases = cf_resp.json().get("releases", [])

# 2. UK Find a Tender (FTS) OCDS Release Packages
fts_resp = httpx.get(
    "https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages",
    params={"updatedFrom": since, "limit": 50},
    timeout=30.0,
)
fts_releases = fts_resp.json().get("releases", [])

print(f"Contracts Finder: {len(cf_releases)} | Find a Tender: {len(fts_releases)}")
```

---

## 2. Normalizing Both Portals Into One Flat Schema

Because both portals follow OCDS, a single helper function can normalize titles, buyer names, GBP contract values, CPV codes, submission deadlines, and awarded suppliers across both:

```python
def normalize_ocds(source: str, rel: dict) -> dict:
    tender = rel.get("tender") or {}
    buyer = rel.get("buyer") or {}
    val = tender.get("value") or tender.get("minValue") or {}
    cpv = (tender.get("classification") or {}).get("id")

    suppliers = [
        sup["name"]
        for aw in (rel.get("awards") or [])
        for sup in (aw.get("suppliers") or [])
        if isinstance(sup, dict) and sup.get("name")
    ]

    return {
        "source": source,
        "ocid": rel.get("ocid"),
        "publishedDate": rel.get("date"),
        "tags": rel.get("tag") or [],
        "title": tender.get("title"),
        "buyerName": buyer.get("name"),
        "valueAmount": val.get("amount"),
        "valueCurrency": val.get("currency"),
        "cpvCode": cpv,
        "submissionDeadline": (tender.get("tenderPeriod") or {}).get("endDate"),
        "awardedSuppliers": suppliers,
    }
```

### Two Real-World OCDS Gotchas to Watch
- **CPV codes aren't always on `tender.classification`:** On many Find a Tender notices, CPV codes live inside `tender.items[].classification` or `additionalClassifications[]` — always scan all three if you filter by CPV prefix (like `72` for IT services or `45` for construction).
- **Stage tags vary (`tender`, `tenderUpdate`, `award`, `awardUpdate`):** Normalize the `tag[]` array into clean `planning` / `tender` / `award` buckets so downstream CRM or Slack filters stay predictable.

---

## Hosted Unified API + MCP Tool (`mcp.apify.com`)

If you want both UK portals merged, deduplicated, filtered by `cpvPrefix`, `keywordFilter`, `stages`, and `minValueGbp`, and ready for **n8n**, **Python**, or **AI Agents via MCP** on 128 MB RAM:

- **Apify Store:** [UK Contracts Finder & Find a Tender OCDS Scraper (MCP Ready)](https://apify.com/iomz/uk-gov-tenders-mcp)
- **Companion EU / US Portals:** Pair with [TED Europa EU Tenders (MCP Ready)](https://apify.com/iomz/ted-europa-tenders-mcp) and [SAM.gov US Federal Contracts (MCP Ready)](https://apify.com/iomz/sam-gov-contracts-mcp) for full UK + EU + US B2G coverage.

### Quick Python Example
```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("iomz/uk-gov-tenders-mcp").call(run_input={
    "sources": ["contracts_finder", "find_a_tender"],
    "daysBack": 14,
    "stages": ["tender"],
    "cpvPrefix": "72",
    "minValueGbp": 50000,
    "maxTenders": 100,
})
for notice in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(notice["source"], notice["buyerName"], notice["valueAmount"], notice["title"])
```
