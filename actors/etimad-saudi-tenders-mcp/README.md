# Etimad Saudi Tenders & Gov Awards Scraper (MCP Ready)

Extract live public Saudi government procurement tenders, RFP submission deadlines, issuing ministries and agencies, primary activities, and tender booklet fees (SAR) directly from **Etimad** (`tenders.etimad.sa`).

Built for KSA B2B contractors, GCC consulting firms, procurement analysts, n8n/Make alerts, and AI bid-intelligence agents via **[mcp.apify.com](https://mcp.apify.com)** — running cleanly on **128 MB RAM** with direct JSON extraction (no Selenium or browser bloat).

---

## Why Use This Actor?
- **Direct Public JSON Endpoint:** Calls Etimad's public visitor endpoint (`AllSupplierTendersForVisitorAsync`) directly — fast, lightweight, and 90% cheaper than legacy `$30/1k` browser scrapers.
- **18+ Structured Commercial Tender Fields:** Extracts `referenceNumber`, `tenderNumber`, `tenderName`, `agencyName`, `branchName`, `primaryActivity`, `bookletPriceSar`, `financialFeesSar`, `inquiryDeadline`, `submissionDeadline`, `offersOpeningDate`, `remainingDays`, `insideKsa`, and direct `detailUrl`.
- **Arabic & English Filtering:** Filter live tenders by publish window (`publishDateId`), Arabic or English keywords (`صيانة`, `تقنية`, `إنشاء`, `IT`), or issuing government entity (`وزارة`, `أمانة`, `جامعة`).
- **Transparent Bundled Pricing:** **$3.00 per 1,000 tenders** (`tender-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `publishDateId` | `integer` | `5` | Etimad publish window ID: `1` = Anytime, `2` = Today, `3` = Last 7 days, `4` = Last 30 days, `5` = Last 60 days. |
| `keywordFilter` | `string` | `""` | Optional case-insensitive Arabic or English keyword matched against `tenderName`, `agencyName`, and `primaryActivity` (e.g. `تقنية`, `صيانة`, `توريد`). |
| `agencyFilter` | `string` | `""` | Optional Arabic or English substring filter on the issuing government agency or branch name (e.g. `وزارة الصحة`). |
| `maxTenders` | `integer` | `100` | Maximum number of matching tenders to extract (`1`–`5000`). |
| `pageSize` | `integer` | `24` | Tenders requested per API page (`6`–`24` recommended). |
| `proxyConfiguration` | `object` | `useApifyProxy: false` | Optional proxy configuration; direct requests work cleanly for normal volumes. |

### Example Input
```json
{
  "publishDateId": 3,
  "keywordFilter": "تقنية",
  "agencyFilter": "",
  "maxTenders": 100,
  "pageSize": 24
}
```

---

## Output Format & Sample Record

Each dataset item represents one public Saudi government tender on Etimad:

```json
{
  "tenderId": 984512,
  "referenceNumber": "261139014821",
  "tenderNumber": "T-2026-4412",
  "tenderName": "تشغيل وصيانة الأنظمة السحابية والأمن السيبراني",
  "tenderType": "منافسة عامة",
  "tenderStatus": "معتمدة",
  "agencyName": "وزارة الصحة",
  "branchName": "الديوان العام",
  "primaryActivity": "تقنية المعلومات والاتصالات",
  "bookletPriceSar": 1500,
  "financialFeesSar": 500,
  "publishDate": "2026-11-28T09:00:00",
  "inquiryDeadline": "2026-12-08T23:59:00",
  "submissionDeadline": "2026-12-15T10:00:00",
  "offersOpeningDate": "2026-12-15T11:00:00",
  "remainingDays": 13,
  "insideKsa": true,
  "detailUrl": "https://tenders.etimad.sa/Tender/DetailsForVisitor?STenderId=...",
  "scrapedAt": "2026-12-02T11:20:00+00:00"
}
```

A `RUN_SUMMARY` JSON record (`publishDateId`, `totalAvailable`, `totalTendersPushed`) is also written to the Key-Value Store.

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/etimad-saudi-tenders-mcp` to Claude, Cursor, or OpenAI Agents:
> *"Fetch the latest Saudi government IT and cybersecurity tenders (`تقنية`) published on Etimad in the last 7 days (`publishDateId: 3`), translate the titles into English, and list the issuing ministry, booklet cost in SAR, and submission deadline."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/etimad-saudi-tenders-mcp").call(run_input={
    "publishDateId": 3,
    "keywordFilter": "تقنية",
    "maxTenders": 50,
})
for tender in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(tender["referenceNumber"], tender["agencyName"], tender["tenderName"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 50 tenders (daily bid monitor) | `$0.003` / tender | **~$0.15** |
| 250 tenders (weekly sector scan) | `$0.003` / tender | **~$0.75** |
| 1,000 tenders (full market export) | `$0.003` / tender | **~$3.00** |

---

## FAQ
- **Do I need an Etimad supplier login?** No. This Actor extracts strictly public visitor-accessible Saudi government tenders.
- **How often should I schedule runs?** Set `publishDateId: 2` (Today) or `publishDateId: 3` (Last 7 days) on a daily Apify Schedule or n8n cron to alert your bid team via Slack/WhatsApp/Email before `inquiryDeadline` passes.
- **Is this compliant with regional data protection rules?** Yes — strictly public commercial government procurement records with zero personal data.
