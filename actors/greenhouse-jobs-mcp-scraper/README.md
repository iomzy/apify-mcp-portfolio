# Greenhouse Jobs & Hiring Signals Scraper (MCP Ready)

Extract structured open job postings, departments, office locations, remote flags, and hiring velocity from any company's public **Greenhouse ATS** job board in seconds.

Built on Greenhouse's direct public JSON API (`boards-api.greenhouse.io`) with **zero headless browsers, zero required proxies, and 128 MB RAM execution**—designed for both scheduled B2B recruiting/GTM pipelines and AI agents calling Apify via **`mcp.apify.com`** (Claude, ChatGPT, Cursor, n8n).

---

## Why Use This Actor?

- **Direct JSON API Speed:** Fetches hundreds of jobs per company in under 2 seconds—no fragile HTML selectors or bloated browser startup.
- **Zero-Crash Reliability:** Gracefully normalizes full Greenhouse URLs (`boards.greenhouse.io/...`, `job-boards.greenhouse.io/...`) and logs invalid/404 board tokens without crashing your batch run.
- **24-Hour & N-Day Recency Filter:** Filter jobs published or updated in the last 1, 7, or 30 days (`postedWithinDays`) for daily GTM sales-trigger alerts and job-board syncs.
- **MCP-First Schema:** Clean, typed JSON input/output schemas so AI agents can query hiring signals automatically via `mcp.apify.com`.
- **Transparent Pay-Per-Event Pricing:** Platform compute is bundled into the result price (`$0.90 / 1,000 jobs`) with `apify-actor-start` enabled and zero hidden proxy surcharges.

---

## Input Example

```json
{
  "companySlugs": [
    "anthropic",
    "figma",
    "https://boards.greenhouse.io/airbnb"
  ],
  "keywordFilter": "engineer",
  "departmentFilter": "",
  "locationFilter": "",
  "remoteOnly": false,
  "postedWithinDays": 7,
  "includeContent": false,
  "maxJobsPerCompany": 100,
  "maxTotalJobs": 500
}
```

## Output Example

```json
{
  "jobId": 4982101008,
  "internalJobId": 4612399008,
  "requisitionId": "ENG-2026-042",
  "companySlug": "anthropic",
  "companyName": "Anthropic",
  "title": "Senior Backend Engineer, Inference",
  "primaryDepartment": "Engineering",
  "departments": ["Engineering"],
  "location": "San Francisco, CA | Remote (US)",
  "offices": ["San Francisco"],
  "isRemote": true,
  "firstPublished": "2026-11-24T18:10:00-05:00",
  "updatedAt": "2026-11-27T11:42:15-05:00",
  "applicationDeadline": null,
  "language": "en",
  "jobUrl": "https://job-boards.greenhouse.io/anthropic/jobs/4982101008",
  "descriptionText": null,
  "descriptionHtml": null,
  "scrapedAt": "2026-11-28T20:00:00+00:00"
}
```

## Using With AI Agents (`mcp.apify.com`)

Connect this Actor to Claude Desktop, Cursor, or ChatGPT via Apify's MCP server (`https://mcp.apify.com`) and prompt:

> *"Check Greenhouse jobs for Anthropic, Figma, and Stripe posted in the last 7 days for remote engineering roles, and summarize which teams are hiring fastest."*

## Data Compliance

Extracts strictly **public corporate job postings** published on public company career boards. Zero personal contact data or candidate PII is collected.
