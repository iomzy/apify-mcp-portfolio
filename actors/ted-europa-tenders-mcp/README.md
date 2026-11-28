# TED Europa EU Tenders & Procurement API Scraper (MCP Ready)

Extract official European Union public procurement notices, CPV codes, contracting authorities, contract natures, and submission deadlines directly from **TED Europa's official v3 Search API** (`api.ted.europa.eu/v3/notices/search`).

Unlike HTML scrapers that get blocked by TED's AWS WAF CAPTCHA on the web UI, this Actor queries the clean REST JSON API directly on **128 MB RAM with zero proxies**—built for B2G sales teams, bid-monitoring pipelines, and AI agents via **`mcp.apify.com`**.

## Key Features
- **Zero WAF / Zero Browser Overhead:** Calls `api.ted.europa.eu/v3/notices/search` directly with automatic pagination.
- **Flexible Filtering:** Filter by CPV codes (`72000000`, `45000000`), ISO-3 buyer countries (`DEU`, `FRA`, `NLD`), publication date (`publishedAfter`), or full TED expert queries.
- **Clean Multilingual Extraction:** Automatically normalizes multilingual titles/buyers into your preferred language (`eng`, `deu`, `fra`, etc.) with fallback.
- **Bundled PPE Pricing:** `$1.50 / 1,000 notices` (platform compute included).
