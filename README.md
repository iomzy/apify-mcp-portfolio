# Apify Store & MCP Data Portfolio (`iOmz`)

A portfolio of **11 lightweight, low-RAM HTTP/JSON Apify Actors & MCP Data Tools** built for recurring B2B/B2G intelligence and AI-agent discovery via `mcp.apify.com`.

## Portfolio Actors (`iOmz`)

| # | Actor | Region / Vertical | PPE Price | Store / Console URL |
|---:|---|---|---:|---|
| 1 | `greenhouse-jobs-mcp-scraper` | Global B2B ATS | `$0.90 / 1,000` | https://apify.com/iomz/greenhouse-jobs-mcp-scraper |
| 2 | `ashby-lever-jobs-mcp` | Global B2B ATS | `$0.90 / 1,000` | https://apify.com/iomz/ashby-lever-jobs-mcp |
| 3 | `ted-europa-tenders-mcp` | EU B2G Tenders | `$1.50 / 1,000` | https://apify.com/iomz/ted-europa-tenders-mcp |
| 4 | `sam-gov-contracts-mcp` | US B2G Contracts | `$1.50 / 1,000` | https://apify.com/iomz/sam-gov-contracts-mcp |
| 5 | `etimad-saudi-tenders-mcp` | KSA B2G Tenders | `$3.00 / 1,000` | https://apify.com/iomz/etimad-saudi-tenders-mcp |
| 6 | `salla-store-catalog-mcp` | KSA D2C E-Com | `$1.50 / 1,000` | https://apify.com/iomz/salla-store-catalog-mcp |
| 7 | `importyeti-suppliers-mcp` | Global Supply Chain | `$4.99 / 1,000` | https://apify.com/iomz/importyeti-suppliers-mcp |
| 8 | `clutch-agencies-mcp-scraper` | Global B2B Agencies | `$4.50 / 1,000` | https://apify.com/iomz/clutch-agencies-mcp-scraper |
| 9 | `shopify-store-catalog-mcp` | Global D2C E-Com | `$0.75 / 1,000` | https://apify.com/iomz/shopify-store-catalog-mcp |
| 10 | `sec-edgar-form-d-mcp` | US VC / Funded Startups | `$15.00 / 1,000` | https://apify.com/iomz/sec-edgar-form-d-mcp |
| 11 | `uk-gov-tenders-mcp` | UK B2G OCDS Tenders | `$4.50 / 1,000` | https://apify.com/iomz/uk-gov-tenders-mcp |

## Structure
- `actors/` — All 11 Apify Python Actors (`128–256 MB` RAM, bundled PPE, strict input/output/dataset schemas)
- `assets/icons/` — Custom dark-theme icons for all 11 Actors
- `marketing/` — Zero-ad launch posts, Dev.to SEO tutorials, MCP directory submissions, and 7 importable n8n workflow JSONs
- `scripts/` — Reconnaissance, GitHub stale-repo scanner, deterministic rubric scorer, HTTP/WAF prober, and daily health check (`health_check.py`)
- `reports/` — `shortlist.md` and `portfolio_go_no_go.md`
- `data/` — Audited supply/demand and technical inspection JSON datasets
