---
title: How to Extract Saudi Etimad Government Tenders in Clean JSON with Python (No Selenium)
published: false
tags: python, webscraping, saudiarabia, automation
---

If you build B2B/B2G procurement tools or n8n tender alerts for the Saudi market, scraping the **Etimad** web portal (`tenders.etimad.sa`) with Selenium or Playwright usually breaks on F5 BIG-IP Shape Security pagination traps.

However, Etimad's public visitor portal exposes a clean JSON XHR endpoint (`AllSupplierTendersForVisitorAsync`) that returns 43 structured commercial tender fields—no headless browser needed.

## 1. Direct Python HTTP/JSON Example

```python
import httpx

url = "https://tenders.etimad.sa/Tender/AllSupplierTendersForVisitorAsync"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": "https://tenders.etimad.sa/Tender/AllTendersForVisitor",
}
params = {"PageSize": 24, "PublishDateId": 5, "pageNumber": 1}

r = httpx.get(url, headers=headers, params=params, timeout=30.0)
data = r.json()
print("Total available:", data.get("totalCount"))
for t in data.get("data", [])[:5]:
    print(t["referenceNumber"], "|", t["tenderName"], "|", t["agencyName"], "|", t["lastOfferPresentationDate"])
```

## 2. Fields You Get Back Automatically
- `referenceNumber` & `tenderNumber`
- `tenderName`, `tenderTypeName`, `tenderStatusName`
- `agencyName`, `branchName`, `tenderActivityName`
- `condetionalBookletPrice` (SAR), `financialFees` (SAR)
- `lastEnqueriesDate`, `lastOfferPresentationDate`, `offersOpeningDate`, `remainingDays`

## 3. Production Actor & MCP Agent Integration (`mcp.apify.com`)
If you want retry handling, normalized camelCase output, keyword/agency filtering, and native Claude/Cursor/n8n integration without maintaining your own script, I packaged this into a 128 MB Apify Actor:

- **Apify Store:** https://apify.com/iomz/etimad-saudi-tenders-mcp
- **n8n Sync Endpoint:** `POST https://api.apify.com/v2/acts/iomz~etimad-saudi-tenders-mcp/run-sync-get-dataset-items`

*(Strictly extracts public Saudi government commercial tenders—zero personal PII.)*
