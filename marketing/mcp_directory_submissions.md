# MCP Directory Submission Pack (`iOmz` Apify Data Tools Suite)

Use these ready-to-paste entries to submit your `mcp.apify.com` tools to **Smithery (`smithery.ai`)**, **Glama (`glama.ai/mcp/servers`)**, **PulseMCP (`pulsemcp.com`)**, **MCP.so**, and **`awesome-mcp-servers`** (GitHub PR).

## Short Title
`Apify B2B, GovCon & E-Commerce MCP Data Suite (iOmz)`

## One-Line Tagline
Lightweight 128 MB HTTP/JSON Apify Actors exposing structured B2B hiring signals, US/EU/KSA government tenders, Shopify/Salla catalogs, Clutch agencies, and ImportYeti supply-chain data to Claude, Cursor, and n8n via `mcp.apify.com`.

## Included MCP-Ready Tools (`https://apify.com/iomz`)
1. **Shopify Storefront Catalog & Price Monitor** (`iomz/shopify-store-catalog-mcp`) — Direct `/products.json` extractor for SKU prices, discounts, variants, and live stock across any Shopify store.
2. **Greenhouse ATS Hiring Signals** (`iomz/greenhouse-jobs-mcp-scraper`) — Public Greenhouse job boards with 24h/N-day recency filters and `/departments` enrichment.
3. **Ashby & Lever Startup ATS Jobs** (`iomz/ashby-lever-jobs-mcp`) — Unified JSON feed across Ashby and Lever startup boards.
4. **TED Europa EU Procurement Tenders** (`iomz/ted-europa-tenders-mcp`) — Queries TED v3 Search API directly (bypassing the web UI AWS WAF CAPTCHA).
5. **SAM.gov US Federal Contracts & RFPs** (`iomz/sam-gov-contracts-mcp`) — Direct HAL+JSON extractor for active federal opportunities and awards.
6. **Etimad Saudi Government Tenders** (`iomz/etimad-saudi-tenders-mcp`) — Public KSA procurement notices, deadlines, and booklet fees.
7. **Salla Saudi Store Catalog Monitor** (`iomz/salla-store-catalog-mcp`) — Direct `api.salla.dev` storefront SKU/price/stock extractor.
8. **ImportYeti US Supply-Chain Intelligence** (`iomz/importyeti-suppliers-mcp`) — Public sea-shipment supplier tables, HS codes, and recent BOLs.
9. **Clutch.co B2B Agency Directory** (`iomz/clutch-agencies-mcp-scraper`) — Verified B2B agencies, rates, ratings, and clean direct website URLs.

## Claude Desktop / Cursor MCP Config Snippet
```json
{
  "mcpServers": {
    "apify-iomz": {
      "url": "https://mcp.apify.com/?actors=iomz/shopify-store-catalog-mcp,iomz/greenhouse-jobs-mcp-scraper,iomz/ted-europa-tenders-mcp,iomz/sam-gov-contracts-mcp,iomz/clutch-agencies-mcp-scraper"
    }
  }
}
```
