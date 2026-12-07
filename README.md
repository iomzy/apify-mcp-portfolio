# Apify Store & MCP Data Portfolio (`iomz`)

A production portfolio of **11 lightweight, low-RAM (`128–256 MB`) HTTP/JSON Apify Actors & Model Context Protocol (MCP) Data Tools** built for recurring B2B/B2G market intelligence, supply-chain due diligence, automated n8n/Make pipelines, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

Every Actor runs without headless browser bloat, includes **platform compute bundled into transparent Pay-Per-Event (PPE) pricing**, and extracts strictly **public commercial or government records** (zero personal contact PII).

---

## Live Apify Store & MCP Tools (`iomz`)

| # | Actor | Region / Vertical | RAM | PPE Price | Apify Store URL |
|---:|---|---|---:|---:|---|
| 1 | `sec-edgar-form-d-mcp` | US VC / Funded Startups (Form D XML) | 128 MB | `$15.00 / 1,000` | https://apify.com/iomz/sec-edgar-form-d-mcp |
| 2 | `importyeti-suppliers-mcp` | Global Supply Chain (US CBP Sea Freight) | 256 MB | `$4.99 / 1,000` | https://apify.com/iomz/importyeti-suppliers-mcp |
| 3 | `clutch-agencies-mcp-scraper` | Global B2B Agencies, Rates & Reviews | 256 MB | `$4.50 / 1,000` | https://apify.com/iomz/clutch-agencies-mcp-scraper |
| 4 | `uk-gov-tenders-mcp` | UK B2G Procurement (Unified OCDS API) | 128 MB | `$4.50 / 1,000` | https://apify.com/iomz/uk-gov-tenders-mcp |
| 5 | `etimad-saudi-tenders-mcp` | Saudi Arabia B2G Tenders (Etimad) | 128 MB | `$3.00 / 1,000` | https://apify.com/iomz/etimad-saudi-tenders-mcp |
| 6 | `ted-europa-tenders-mcp` | EU B2G Tenders (TED v3 Search API) | 128 MB | `$1.50 / 1,000` | https://apify.com/iomz/ted-europa-tenders-mcp |
| 7 | `sam-gov-contracts-mcp` | US Federal Contracts & RFPs (SAM.gov) | 128 MB | `$1.50 / 1,000` | https://apify.com/iomz/sam-gov-contracts-mcp |
| 8 | `salla-store-catalog-mcp` | Saudi / GCC D2C E-Com (`api.salla.dev`) | 128 MB | `$1.50 / 1,000` | https://apify.com/iomz/salla-store-catalog-mcp |
| 9 | `greenhouse-jobs-mcp-scraper` | Global Startup Hiring Signals (Greenhouse) | 128 MB | `$0.90 / 1,000` | https://apify.com/iomz/greenhouse-jobs-mcp-scraper |
| 10 | `ashby-lever-jobs-mcp` | Global Startup Hiring Signals (Ashby + Lever) | 128 MB | `$0.90 / 1,000` | https://apify.com/iomz/ashby-lever-jobs-mcp |
| 11 | `shopify-store-catalog-mcp` | Global D2C E-Com Variants & Prices | 128 MB | `$0.75 / 1,000` | https://apify.com/iomz/shopify-store-catalog-mcp |

---

## Connect to Claude Desktop, Cursor, or Windsurf via MCP

All 11 Actors work out of the box over Apify's hosted Model Context Protocol server (`https://mcp.apify.com`). Add the actors you want to expose in your MCP client config:

```json
{
  "mcpServers": {
    "apify-b2b-b2g-data": {
      "url": "https://mcp.apify.com/sse?actors=iomz/sec-edgar-form-d-mcp,iomz/importyeti-suppliers-mcp,iomz/clutch-agencies-mcp-scraper,iomz/ted-europa-tenders-mcp,iomz/uk-gov-tenders-mcp,iomz/sam-gov-contracts-mcp,iomz/greenhouse-jobs-mcp-scraper,iomz/ashby-lever-jobs-mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_API_TOKEN"
      }
    }
  }
}
```

### Example AI Agent Prompts
- **Supply Chain Due Diligence:** *"Look up `patagonia` and `allbirds` on ImportYeti, compare their country concentration by shipment share, highlight shared overseas factories, and list top HS codes."*
- **Funded Startup Radar:** *"Find newly funded US Technology startups that filed an initial SEC Form D in the last 14 days raising at least $2M, exclude pooled investment funds, and summarize HQ and lead executives."*
- **EU / UK / US / KSA Tender Intelligence:** *"Search EU TED Europa (`72000000`) and UK Contracts Finder/Find a Tender for cloud & cybersecurity tenders published in the last 14 days."*
- **Competitor Hiring Radar:** *"Check open roles posted in the last 7 days at `anthropic` and `figma` (Greenhouse) plus `linear` and `ramp` (Ashby) and summarize team growth."*

---

## Technical Engineering Guides (Dev.to)

Deep-dive Python walkthroughs covering every underlying API, Next.js RSC parser, and TLS pattern behind these Actors:

1. [How to Query the TED Europa v3 Procurement API Without Hitting AWS WAF 405 Blocks (Python + MCP)](https://dev.to/iomz/how-to-query-the-ted-europa-v3-procurement-api-without-hitting-aws-waf-405-blocks-python-mcp-5h5p)
2. [How to Extract Salla Saudi Storefront Catalogs & Live SAR Prices via `api.salla.dev` (No Selenium)](https://dev.to/iomz/how-to-extract-salla-saudi-storefront-catalogs-live-sar-prices-via-apisalladev-no-selenium-1mll)
3. [How to Extract Saudi Etimad Government Tenders in Clean JSON with Python (No Selenium)](https://dev.to/iomz/how-to-extract-saudi-etimad-government-tenders-in-clean-json-with-python-no-selenium-35k2)
4. [How to Track Newly Funded US Startups via SEC EDGAR Form D XML in Python (No API Key)](https://dev.to/iomz/how-to-track-newly-funded-us-startups-via-sec-edgar-form-d-xml-in-python-no-api-key-44oe)
5. [How to Query Both UK Government Tender APIs (Contracts Finder + Find a Tender) in Unified OCDS JSON](https://dev.to/iomz/how-to-query-both-uk-government-tender-apis-contracts-finder-find-a-tender-in-unified-ocds-json-30fc)
6. [How to Scrape Clutch.co B2B Agencies in Python on 256 MB RAM (Decode Redirect URLs + Full Service Charts, No Playwright)](https://dev.to/iomz/how-to-scrape-clutchco-b2b-agencies-in-python-on-256-mb-ram-decode-redirect-urls-full-service-2af)
7. [How to Extract ImportYeti US Importer Supplier Tables & HS Codes from Next.js RSC Payloads in Python](https://dev.to/iomz/how-to-extract-importyeti-us-importer-supplier-tables-hs-codes-from-nextjs-rsc-payloads-in-python-4a07)
8. [How to Track Competitor Hiring Signals Across Greenhouse, Ashby, and Lever Public JSON APIs in Python](https://dev.to/iomz/how-to-track-competitor-hiring-signals-across-greenhouse-ashby-and-lever-public-json-apis-in-415e)

---

## Importable n8n Workflow Templates (`marketing/n8n/`)

Ready-to-import JSON workflows built for n8n:
- [`importyeti_supply_chain_risk_audit.json`](marketing/n8n/importyeti_supply_chain_risk_audit.json) — **Interactive Supply-Chain Concentration & Competitor Factory Audit** (Form Trigger → Parallel ImportYeti Apify lookups → Deterministic HHI & Shared Factory Engine → OpenAI Structured Risk Strategist → HTML Report + CSV Email Attachment via Gmail + Google Sheets KPI Log + Slack High-Risk Escalation)
- [`sec_form_d_ai_startup_pipeline.json`](marketing/n8n/sec_form_d_ai_startup_pipeline.json) — AI-Scored Newly Funded US Startup Outbound Pipeline (SEC Form D + OpenAI + Google Sheets CRM + Slack)
- [`clutch_agencies_lead_list.json`](marketing/n8n/clutch_agencies_lead_list.json) — Verified B2B Agency Lead List Builder (Clutch.co → Google Sheets)
- [`competitor_hiring_radar.json`](marketing/n8n/competitor_hiring_radar.json) — Competitor Hiring Signal Tracker (Greenhouse + Ashby/Lever → Slack/Sheets)
- [`gov_tenders_digest.json`](marketing/n8n/gov_tenders_digest.json) — Multi-Region Government Tender Digest (TED Europa + SAM.gov)
- [`etimad_saudi_tenders_alert.json`](marketing/n8n/etimad_saudi_tenders_alert.json) — Saudi Etimad Daily Tender Alert
- [`salla_price_monitor.json`](marketing/n8n/salla_price_monitor.json) — Saudi Salla Store Competitor Price Monitor
- [`importyeti_supplier_radar.json`](marketing/n8n/importyeti_supplier_radar.json) — Scheduled Weekly US Importer Supplier Radar

---

## Repository Structure
- `actors/` — Source code, Dockerfiles, input/output/dataset schemas, and READMEs for all 11 Python Apify Actors
- `assets/icons/` — Custom dark-theme vector/PNG icons for all 11 Actors
- `marketing/` — Dev.to SEO engineering guides (`marketing/devto/`), importable n8n workflow JSONs (`marketing/n8n/`), and launch materials
- `scripts/` — Daily automated portfolio health monitor (`scripts/health_check.py`), WAF prober, and rubric scorer
- `.github/workflows/daily-health-check.yml` — Automated daily Store index, build, icon, and pricing monitor across all 11 Actors
- `reports/` & `data/` — Audited supply/demand and technical inspection artifacts
