# Ashby & Lever Tech Jobs Scraper (MCP Ready)

Extract structured open job postings, departments, teams, office locations, remote flags, and hiring velocity from both **Ashby** (`api.ashbyhq.com/posting-api/job-board/{slug}`) and **Lever** (`api.lever.co/v0/postings/{slug}?mode=json`) in a **single unified JSON schema**.

Runs on **128 MB RAM with zero browsers and zero proxies** — built for B2B GTM hiring-signal workflows, recruiting agencies, startup market research, n8n/Make alerts, and AI agents via **[mcp.apify.com](https://mcp.apify.com)**.

---

## Why Use This Actor?
- **Two Top Startup ATS Platforms in One Unified Schema:** Scrape modern AI/tech boards on Ashby (`linear`, `ramp`, `openai`, `notion`) and Lever (`palantir`, `netflix`, `spotify`) in a single run with identical normalized output fields.
- **Fast Concurrent REST JSON:** Fetches up to 10 company boards concurrently on 128 MB RAM — 10x–30x faster than browser-based career-page scrapers.
- **Rich GTM & Recruiting Filters:** Filter directly by `keywordFilter`, `departmentFilter`, `locationFilter`, `remoteOnly`, and `postedWithinDays` (e.g. `1` for last-24-hour alerts, `7` for weekly digests).
- **Lean by Default for MCP:** Keeps `includeContent: false` by default so AI agents get compact, high-signal payloads; toggle `true` when you need full job descriptions (`descriptionText` / `descriptionHtml`).
- **Transparent Bundled Pricing:** **$0.90 per 1,000 jobs** (`job-result` event, platform usage included).

---

## Input Parameters

| Field | Type | Default | Description |
|---|---|---|---|
| `ashbySlugs` | `string[]` | `["linear", "ramp"]` | Ashby board slugs or full `jobs.ashbyhq.com/{slug}` URLs. |
| `leverSlugs` | `string[]` | `["palantir"]` | Lever board slugs or full `jobs.lever.co/{slug}` URLs. |
| `keywordFilter` | `string` | `""` | Case-insensitive keyword matched against title, department, or team. |
| `departmentFilter` | `string` | `""` | Substring filter on department or team name (e.g. `Engineering`, `Sales`). |
| `locationFilter` | `string` | `""` | Substring filter on job location or country (e.g. `New York`, `London`). |
| `remoteOnly` | `boolean` | `false` | Return only roles marked remote or distributed. |
| `postedWithinDays` | `integer` | `0` | Return jobs published within the last N days (`0` = all active roles). |
| `includeContent` | `boolean` | `false` | Include full `descriptionText` and `descriptionHtml`. |
| `maxJobsPerBoard` | `integer` | `100` | Max matched jobs emitted per company board (sorted newest-first). |
| `maxTotalJobs` | `integer` | `500` | Hard cap on total jobs across all boards in one run. |

### Example Input
```json
{
  "ashbySlugs": ["linear", "ramp"],
  "leverSlugs": ["palantir"],
  "keywordFilter": "engineer",
  "remoteOnly": false,
  "postedWithinDays": 7,
  "includeContent": false,
  "maxJobsPerBoard": 100
}
```

---

## Output Format & Sample Record

```json
{
  "atsProvider": "ashby",
  "companySlug": "linear",
  "jobId": "c841f9e0-2a14-4d88-b91e-123456789abc",
  "title": "Senior Product Engineer",
  "department": "Engineering",
  "team": "Core Product",
  "employmentType": "FullTime",
  "location": "Remote (US / Europe)",
  "isRemote": true,
  "workplaceType": "Remote",
  "publishedAt": "2026-11-28T16:10:00+00:00",
  "jobUrl": "https://jobs.ashbyhq.com/linear/c841f9e0-2a14-4d88-b91e-123456789abc",
  "applyUrl": "https://jobs.ashbyhq.com/linear/c841f9e0-2a14-4d88-b91e-123456789abc/application",
  "scrapedAt": "2026-12-02T11:25:00+00:00"
}
```

---

## Use with AI Agents (MCP) & Automation

### MCP Prompt Example (`mcp.apify.com`)
> *"Check open roles posted in the last 7 days at `linear`, `ramp` (Ashby), and `palantir` (Lever), group new roles by department, and highlight any GTM or AI engineering hiring spikes."*

### Python API Example
```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("iomz/ashby-lever-jobs-mcp").call(run_input={
    "ashbySlugs": ["linear", "ramp"],
    "leverSlugs": ["palantir"],
    "postedWithinDays": 7,
})
for job in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(job["atsProvider"], job["companySlug"], job["title"], job["location"])
```

---

## Pricing & Cost Estimator

Pay-Per-Event (PPE) with **platform usage included**:

| Run Volume | Event Price | Estimated Total Cost |
|---|---:|---:|
| 100 jobs (daily competitor radar) | `$0.0009` / job | **~$0.09** |
| 1,000 jobs (multi-company hiring sweep) | `$0.0009` / job | **~$0.90** |
| 10,000 jobs (venture portfolio analysis) | `$0.0009` / job | **~$9.00** |

---

## FAQ
- **Need Greenhouse boards too?** Pair this with [Greenhouse Jobs & Hiring Signals Scraper (MCP Ready)](https://apify.com/iomz/greenhouse-jobs-mcp-scraper) for matching `$0.90/1k` Greenhouse ATS coverage.
- **Does this collect candidate or recruiter PII?** No — strictly public company job postings from official public ATS posting APIs.
