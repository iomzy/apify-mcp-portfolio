# Clutch.co B2B Agencies, Rates & Reviews Scraper (MCP Ready)

Extract structured B2B agency listings from **Clutch.co** directory categories — including **clean direct agency website URLs** (decoded from Clutch redirect links with tracking parameters stripped), hourly rates, minimum project sizes, employee counts, verified client ratings, review counts, verification badges, and full service-focus percentage breakdowns.

Built for **AI Agents (MCP)**, B2B lead enrichment, competitive agency benchmarking, and n8n/Make sales workflows.

## Key Features
- **Fast 256 MB RAM HTTP Extraction:** Runs without headless browser bloat — pulls 80+ agency cards per page in seconds for fast AI agent / MCP responses.
- **Direct Website URL Decoding:** Automatically unwraps `r.clutch.co/redirect` links and strips `utm_*` tracking parameters so you get clean, clickable agency domains ready for CRM import.
- **Full Service Focus Breakdown:** Parses the entire Clutch service chart (not just the top 3 visible labels) with exact percentages (e.g., `30% Search Engine Optimization`, `25% PPC`).
- **Organic vs. Sponsored Control:** Flags every listing with `isSponsored` / `listingType` and lets you exclude sponsored placements via `includeSponsored: false`.
- **Built-in Lead Qualification Filters:** Filter directly by `verifiedOnly`, `minRating`, `minReviews`, and `locationFilter` before saving to your dataset.
- **Public Commercial Directory Data Only:** Strictly public B2B company profiles — no personal contact scraping.

## Example Input
```json
{
  "categoryUrls": [
    "https://clutch.co/agencies/digital-marketing"
  ],
  "maxAgenciesPerCategory": 50,
  "includeSponsored": true,
  "verifiedOnly": false,
  "minRating": 4.5,
  "minReviews": 10,
  "locationFilter": ""
}
```

## Example Output Item
```json
{
  "clutchId": "25800",
  "companyName": "Ignite Visibility",
  "profileUrl": "https://clutch.co/profile/ignite-visibility",
  "websiteUrl": "https://ignitevisibility.com",
  "isSponsored": true,
  "listingType": "Sponsor",
  "listPosition": 1,
  "rating": 4.8,
  "reviewCount": 175,
  "verificationTier": "Premier Verified",
  "minProjectSize": "$1,000+",
  "hourlyRate": "$100 - $149 / hr",
  "employeeCount": "250 - 999",
  "location": "San Diego, CA",
  "topService": "Search Engine Optimization",
  "serviceFocus": [
    { "service": "Search Engine Optimization", "sharePct": 30 },
    { "service": "Pay Per Click", "sharePct": 25 }
  ],
  "reviewSummary": "Client praised measurable organic traffic growth and proactive communication.",
  "categoryUrl": "https://clutch.co/agencies/digital-marketing",
  "scrapedAt": "2026-11-29T07:05:00+00:00"
}
```

## Use with AI Agents (MCP)
Connect this Actor via [mcp.apify.com](https://mcp.apify.com) to Claude, Cursor, Windsurf, or OpenAI Agents:
> *"Find the top 30 Premier Verified AI development agencies on Clutch.co (`it-services/artificial-intelligence`) with at least a 4.8 rating and 15+ reviews, and compare their hourly rates and locations."*

## Pricing
Pay-Per-Event (PPE): **$4.50 per 1,000 agencies** (`agency-result` event, platform usage bundled).
