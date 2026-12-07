# Greenhouse Jobs & Hiring Signals Scraper (MCP Ready)

Extract structured open job postings, departments, office locations, remote flags, and hiring velocity from any company's public **Greenhouse ATS** job board (`boards-api.greenhouse.io/v1/boards/{slug}/jobs`).

Runs on **128 MB RAM with zero headless browsers and zero required proxies** — engineered for daily B2B recruiting and GTM hiring-signal pipelines, n8n/Make alerts, startup market research, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **Direct Public JSON API Speed:** Fetches up to 10 Greenhouse company boards concurrently in seconds — no brittle HTML selectors or slow headless browsers.
- **Automatic Department Enrichment:** When `includeContent: false` (default), Greenhouse omits departments from `/jobs` — this Actor automatically enriches every job via the lightweight `/departments` endpoint so `primaryDepartment` and `departments` are always populated.
- **URL Normalization & Zero-Crash Batching:** Accepts bare board tokens (`anthropic`, `figma`) or full URLs (`boards.greenhouse.io/...`, `job-boards.greenhouse.io/...`) and logs invalid/404 slugs cleanly without failing the rest of your batch.
- **Recency & Hiring-Trigger Filters:** Filter by `postedWithinDays` (`1` for last-24h GTM triggers, `7` for weekly digests), `remoteOnly`, `keywordFilter`, `departmentFilter`, and `locationFilter` (sorted newest-first).
- **Transparent Bundled Pricing:** **$0.90 per 1,000 jobs** (`job-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `companySlugs` | `string[]` | `["anthropic", "figma"]` | Greenhouse board tokens (e.g. `anthropic`, `figma`, `stripe`) or full `boards.greenhouse.io` / `job-boards.greenhouse.io` URLs. |
| `keywordFilter` | `string` | `""` | Case-insensitive keyword matched against job title and department (e.g. `engineer`, `sales`, `AI`). |
| `matchKeywordInDescription` | `boolean` | `false` | When `true` (with `includeContent: true`), also matches `keywordFilter` inside full job descriptions. |
| `departmentFilter` | `string` | `""` | Case-insensitive substring filter on department name (e.g. `Engineering`, `Sales`, `Product`). |
| `locationFilter` | `string` | `""` | Case-insensitive substring filter on job location or office names (e.g. `San Francisco`, `London`, `Remote`). |
| `remoteOnly` | `boolean` | `false` | Return only roles flagged as remote or distributed in location, title, or Greenhouse metadata. |
| `postedWithinDays` | `integer` | `0` | Return jobs published or updated within the last N days (`0` = all active postings). |
| `includeContent` | `boolean` | `false` | Fetch full `descriptionHtml` and clean plain-text `descriptionText`. Keep `false` for lean MCP payloads. |
| `maxJobsPerCompany` | `integer` | `100` | Maximum matched jobs emitted per company board (sorted newest-first, `1`–`5000`). |
| `maxTotalJobs` | `integer` | `500` | Hard cap on total jobs pushed across all boards in one run (`1`–`50000`). |
| `concurrency` | `integer` | `5` | Number of company boards fetched concurrently (`1`–`10`). |
| `proxyConfiguration` | `object` | `useApifyProxy: false` | Optional proxy settings (Greenhouse's public JSON API works directly without proxies). |

### Example Input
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

---

## Output Format & Sample Record

Each item in the default dataset represents one active Greenhouse job posting:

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
  "scrapedAt": "2026-12-07T14:00:00+00:00"
}
```

A compact `RUN_SUMMARY` record (`boardsRequested`, `boardsSucceeded`, `boardsFailed`, `totalJobsPushed`) is also written to the Key-Value Store on every run.

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
Connect `iomz/greenhouse-jobs-mcp-scraper` to Claude, Cursor, Windsurf, or OpenAI Agents:
> *"Check Greenhouse jobs for `anthropic`, `figma`, and `stripe` posted in the last 7 days for remote engineering roles, and summarize which teams are hiring fastest."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/greenhouse-jobs-mcp-scraper").call(run_input={
    "companySlugs": ["anthropic", "figma", "stripe"],
    "postedWithinDays": 7,
    "remoteOnly": True,
    "maxJobsPerCompany": 100,
})
for job in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(job["companySlug"], job["primaryDepartment"], job["title"], job["jobUrl"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included** (no extra CU or proxy surcharges):

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 100 jobs (daily competitor radar / MCP) | `$0.0009` / job | **~$0.09** |
| 1,000 jobs (weekly multi-company sweep) | `$0.0009` / job | **~$0.90** |
| 10,000 jobs (full portfolio hiring benchmark) | `$0.0009` / job | **~$9.00** |

---

## FAQ
- **Need Ashby and Lever boards too?** Pair this Actor with [Ashby & Lever Tech Jobs Scraper (MCP Ready)](https://apify.com/iomz/ashby-lever-jobs-mcp) at the same `$0.90 / 1,000 jobs` bundled price.
- **How do I find a company's Greenhouse board slug?** Open the company's careers page and inspect the link `boards.greenhouse.io/{slug}` or `job-boards.greenhouse.io/{slug}` — or paste the full URL directly into `companySlugs`.
- **Does this collect candidate or recruiter PII?** No — strictly public corporate job postings from Greenhouse's official public boards API.
