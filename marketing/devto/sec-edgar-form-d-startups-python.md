---
title: How to Track Newly Funded US Startups via SEC EDGAR Form D XML in Python (No API Key)
published: false
description: Every US startup raising private VC or angel capital files an official SEC Form D. Here is how to query SEC EDGAR's EFTS index and parse Form D XML in Python—filtering out hedge funds automatically.
tags: python, startups, api, finance
---

When a US startup raises a seed round, Series A, or bridge financing under Regulation D, it is legally required to file a **Form D** notice with the SEC within 15 days of its first sale — often weeks or months before any TechCrunch article or Crunchbase update appears.

Better yet, you don't need a paid data subscription or an API key to access these filings. SEC EDGAR exposes both a fast full-text search endpoint (`efts.sec.gov`) and clean structured XML (`primary_doc.xml`) for every Form D filing.

Here is how to query it cleanly in Python (including filtering out hedge funds and VC fund vehicles so you only see real operating startups).

---

## Step 1: Query SEC EDGAR's Official EFTS Index

SEC fair-access policy requires a descriptive `User-Agent` header with contact info and polite rate limiting (under 10 requests/second). Pass `forms=D,D/A` and a rolling date range:

```python
import datetime
import httpx

HEADERS = {
    "User-Agent": "StartupFormDTracker/1.0 (you@yourdomain.com)",
    "Accept": "application/json",
}

today = datetime.date.today()
since = (today - datetime.timedelta(days=14)).isoformat()

resp = httpx.get(
    "https://efts.sec.gov/LATEST/search-index",
    params={
        "forms": "D,D/A",
        "dateRange": "custom",
        "startdt": since,
        "enddt": today.isoformat(),
        "from": 0,
        "size": 25,
    },
    headers=HEADERS,
    timeout=25.0,
)
resp.raise_for_status()
hits = resp.json()["hits"]["hits"]
print("Recent Form D filings found:", len(hits))
```

---

## Step 2: Parse `primary_doc.xml` and Exclude Pooled Investment Funds

The EFTS index gives you each company's `cik` and accession number (`adsh`), which map directly to the official XML filing:

```text
https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh_without_dashes}/primary_doc.xml
```

Most raw Form D scrapers drown you in hedge funds and real estate LP vehicles. Inside `primary_doc.xml`, check `industryGroup/investmentFundInfo/investmentFundType` and `isPooledInvestmentFundType` to strip them out cleanly:

```python
import xml.etree.ElementTree as ET

def parse_form_d(xml_text: str) -> dict | None:
    root = ET.fromstring(xml_text)

    def txt(path: str):
        el = root.find(path)
        return el.text.strip() if el is not None and el.text else None

    industry = txt(".//industryGroup/industryGroupType") or ""
    pooled_type = txt(".//industryGroup/investmentFundInfo/investmentFundType")
    is_pooled = bool(pooled_type or "pooled investment fund" in industry.lower())

    return {
        "entityName": txt(".//primaryIssuer/entityName"),
        "industryGroup": industry,
        "isPooledInvestmentFund": is_pooled,
        "totalOfferingUsd": txt(".//offeringSalesAmounts/totalOfferingAmount"),
        "totalSoldUsd": txt(".//offeringSalesAmounts/totalAmountSold"),
        "city": txt(".//primaryIssuer/issuerAddress/city"),
        "state": txt(".//primaryIssuer/issuerAddress/stateOrCountry"),
        "revenueRange": txt(".//issuerSize/revenueRange"),
    }
```

From each filing you also get `relatedPersonsList/relatedPersonInfo` (the public executive officers and directors listed on Form D), `dateOfFirstSale`, `minimumInvestmentAccepted`, and `federalExemptionsExclusions` (`06b` vs `06c`).

---

## Hosted API + Ready-to-Use MCP Tool (`mcp.apify.com`)

If you want scheduled daily startup funding feeds in n8n/Make/Google Sheets, or an **MCP** tool for Claude, Cursor, or OpenAI Agents without maintaining SEC retry logic and XML parsing yourself, I published this exact 128 MB HTTP/XML extractor on Apify Store:

- **Apify Store:** [SEC EDGAR Form D Funded Startups & VC Filings (MCP Ready)](https://apify.com/iomz/sec-edgar-form-d-mcp)
- **Built-in filters:** `excludePooledFunds: true`, `newFilingsOnly`, `industryFilter` (`Technology`, `Biotechnology`, `Health Care`), `stateFilter`, `minOfferingUsd`, and `minSoldUsd`.

### Quick Python Call
```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("iomz/sec-edgar-form-d-mcp").call(run_input={
    "daysBack": 7,
    "newFilingsOnly": True,
    "excludePooledFunds": True,
    "industryFilter": "Technology",
    "minOfferingUsd": 1000000,
    "maxFilings": 50,
})
for deal in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(deal["entityName"], deal["totalOfferingUsd"], deal["city"], deal["state"])
```

### Use in Claude / Cursor via MCP
Connect `iomz/sec-edgar-form-d-mcp` via `mcp.apify.com` and ask:
> *"Find newly funded US Technology startups that filed an initial Form D in the last 14 days raising at least $2M, exclude pooled funds, and list the company, amount sold, HQ, and lead executive."*
