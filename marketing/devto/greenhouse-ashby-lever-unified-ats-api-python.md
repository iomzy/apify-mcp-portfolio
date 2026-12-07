---
title: How to Track Competitor Hiring Signals Across Greenhouse, Ashby, and Lever Public JSON APIs in Python
published: false
description: Most high-growth tech companies publish open roles on Greenhouse, Ashby, or Lever—and all three expose fast, unauthenticated public JSON endpoints. Here is how to query and normalize all three in Python without headless browsers.
tags: python, api, startups, recruiting
---

Hiring velocity is one of the strongest public leading indicators in B2B sales, recruiting, and venture research. When a SaaS company suddenly posts 8 enterprise Account Executive roles in London or 5 inference engineers in San Francisco, that signal hits their ATS career board weeks before any press release.

Even better: the three dominant startup ATS platforms — **Greenhouse**, **Ashby**, and **Lever** — all expose clean, unauthenticated public JSON endpoints. You don't need Selenium, Playwright, or fragile HTML CSS selectors to monitor hundreds of target companies concurrently.

Here is how the three public JSON endpoints work, the subtle quirks in each one, and how to normalize them into a single unified Python schema.

---

## The 3 Public ATS JSON Endpoints

| ATS Platform | Public Career Board URL | Direct Public JSON API Endpoint |
|---|---|---|
| **Greenhouse** | `boards.greenhouse.io/{slug}` or `job-boards.greenhouse.io/{slug}` | `GET https://boards-api.greenhouse.io/v1/boards/{slug}/jobs` |
| **Ashby** | `jobs.ashbyhq.com/{slug}` | `GET https://api.ashbyhq.com/posting-api/job-board/{slug}` |
| **Lever** | `jobs.lever.co/{slug}` | `GET https://api.lever.co/v0/postings/{slug}?mode=json` |

### Subtle Quirk to Watch Out For on Greenhouse
If you call `boards-api.greenhouse.io/v1/boards/{slug}/jobs` *without* `?content=true` (which keeps payloads 10x smaller and faster), **Greenhouse omits the `departments` array from each job object**.

Instead of downloading megabytes of job HTML just to get department names, make one tiny follow-up call to `/v1/boards/{slug}/departments` and map `job_id -> department_name` in memory.

---

## Unified Async Python Fetcher (`httpx` + `asyncio`)

Here is a clean, lightweight normalizer covering all three platforms concurrently:

```python
import asyncio
import datetime
import httpx

async def fetch_greenhouse(client: httpx.AsyncClient, slug: str) -> list[dict]:
    base = f"https://boards-api.greenhouse.io/v1/boards/{slug}"
    jobs_resp = await client.get(f"{base}/jobs")
    if jobs_resp.status_code != 200:
        return []
    jobs = jobs_resp.json().get("jobs") or []

    # Enrich missing departments cleanly without fetching full HTML content
    dept_map: dict[int, list[str]] = {}
    dept_resp = await client.get(f"{base}/departments")
    if dept_resp.status_code == 200:
        for dept in dept_resp.json().get("departments") or []:
            for j in dept.get("jobs") or []:
                dept_map.setdefault(j["id"], []).append(dept["name"])

    return [
        {
            "atsProvider": "greenhouse",
            "companySlug": slug,
            "jobId": str(j.get("id")),
            "title": j.get("title") or "",
            "department": (dept_map.get(j.get("id")) or [None])[0],
            "location": (j.get("location") or {}).get("name"),
            "publishedAt": j.get("first_published") or j.get("updated_at"),
            "jobUrl": j.get("absolute_url"),
        }
        for j in jobs
    ]


async def fetch_ashby(client: httpx.AsyncClient, slug: str) -> list[dict]:
    resp = await client.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
    if resp.status_code != 200:
        return []
    return [
        {
            "atsProvider": "ashby",
            "companySlug": slug,
            "jobId": str(j.get("id")),
            "title": j.get("title") or "",
            "department": j.get("department"),
            "location": j.get("location"),
            "publishedAt": j.get("publishedAt"),
            "jobUrl": j.get("jobUrl"),
        }
        for j in (resp.json().get("jobs") or [])
    ]


async def fetch_lever(client: httpx.AsyncClient, slug: str) -> list[dict]:
    resp = await client.get(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    if resp.status_code != 200:
        return []
    out = []
    for j in resp.json() or []:
        cats = j.get("categories") or {}
        ts_ms = j.get("createdAt")
        pub = (
            datetime.datetime.fromtimestamp(ts_ms / 1000.0, tz=datetime.timezone.utc).isoformat()
            if isinstance(ts_ms, (int, float))
            else None
        )
        out.append({
            "atsProvider": "lever",
            "companySlug": slug,
            "jobId": str(j.get("id")),
            "title": j.get("text") or "",
            "department": cats.get("department") or cats.get("team"),
            "location": cats.get("location"),
            "publishedAt": pub,
            "jobUrl": j.get("hostedUrl"),
        })
    return out


async def main():
    async with httpx.AsyncClient(timeout=25.0) as client:
        batches = await asyncio.gather(
            fetch_greenhouse(client, "anthropic"),
            fetch_ashby(client, "linear"),
            fetch_lever(client, "palantir"),
        )
    all_jobs = [job for batch in batches for job in batch]
    print(f"Fetched {len(all_jobs)} normalized jobs across 3 ATS platforms.")

asyncio.run(main())
```

---

## Turning Raw Openings Into Daily GTM Hiring Triggers

Once normalized to a common `publishedAt` ISO timestamp, you can filter for `postedWithinDays <= 7` (or `<= 1` for daily Slack/CRM alerts) and spot high-intent events automatically:

- **New Region Expansion:** First EMEA / London / Singapore roles appearing at a US-headquartered prospect.
- **Compliance & Security Buying Signals:** Sudden postings for *Security Engineer*, *GRC Lead*, or *SOC 2 Compliance*.
- **AI / Data Stack Shifts:** Spikes in *ML Infrastructure*, *Data Platform*, or *RevOps* roles.

---

## Hosted APIs + Ready-to-Use MCP Tools (`mcp.apify.com`)

If you want scheduled daily hiring-signal feeds in n8n/Make/Google Sheets — or direct **MCP** tools for Claude, Cursor, or OpenAI Agents with built-in recency, remote, department, and keyword filters — I published both 128 MB JSON Actors on Apify Store:

- **Greenhouse ATS:** [Greenhouse Jobs & Hiring Signals Scraper (MCP Ready)](https://apify.com/iomz/greenhouse-jobs-mcp-scraper) (`$0.90 / 1,000 jobs`)
- **Ashby + Lever ATS:** [Ashby & Lever Tech Jobs Scraper (MCP Ready)](https://apify.com/iomz/ashby-lever-jobs-mcp) (`$0.90 / 1,000 jobs`)
- **Open Portfolio & n8n Templates:** [github.com/iomzy/apify-mcp-portfolio](https://github.com/iomzy/apify-mcp-portfolio)

### Quick Python Call
```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("iomz/ashby-lever-jobs-mcp").call(run_input={
    "ashbySlugs": ["linear", "ramp"],
    "leverSlugs": ["palantir"],
    "postedWithinDays": 7,
    "remoteOnly": False,
})
for job in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(job["atsProvider"], job["companySlug"], job["department"], job["title"])
```

### Use in Claude / Cursor via MCP
Connect both Actors via `mcp.apify.com` and ask:
> *"Check open roles posted in the last 7 days at `anthropic` and `figma` (Greenhouse) alongside `linear` and `ramp` (Ashby), group them by department, and flag any new Sales or AI engineering hiring surges."*
