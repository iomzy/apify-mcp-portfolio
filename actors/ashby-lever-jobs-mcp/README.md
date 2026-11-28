# Ashby & Lever Tech Jobs Scraper (MCP Ready)

Extract structured open job postings from both **Ashby** (`api.ashbyhq.com`) and **Lever** (`api.lever.co`) public ATS job boards in a single unified JSON schema.

Runs on **128 MB RAM with zero browsers and zero required proxies**—engineered for recruiting pipelines, GTM hiring-trigger automation, and AI agents connected via **`mcp.apify.com`**.

## Key Features
- **Dual-ATS Unified Output:** Query Ashby (`linear`, `ramp`, `openai`, `notion`) and Lever (`palantir`, etc.) boards in one run with identical output fields.
- **Direct Public JSON APIs:** Sub-second board fetches, newest-first sorting, and graceful 404 handling.
- **Smart Filters:** Filter by `keywordFilter`, `departmentFilter`, `locationFilter`, `remoteOnly`, and `postedWithinDays`.
- **Transparent PPE Pricing:** Platform usage included (`$0.90 / 1,000 jobs`) with `apify-actor-start` enabled.

## Input Example
```json
{
  "ashbySlugs": ["linear", "ramp"],
  "leverSlugs": ["palantir"],
  "keywordFilter": "engineer",
  "remoteOnly": false,
  "postedWithinDays": 30,
  "maxJobsPerBoard": 50
}
```
