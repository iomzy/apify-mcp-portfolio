---
title: How to Scrape Clutch.co B2B Agencies in Python on 256 MB RAM (Decode Redirect URLs + Full Service Charts, No Playwright)
published: false
description: Most Clutch.co scrapers spin up heavy headless browsers and still return broken r.clutch.co tracking redirects and truncated service lists. Here is how to extract clean agency domains and full service-focus charts over lightweight HTTP in Python.
tags: python, webscraping, b2b, api
---

If you have ever tried building a B2B agency lead list or market benchmark from **Clutch.co**, you probably ran into three annoying problems right away:

1. **Standard `requests` / `httpx` gets hit with HTTP 403**, pushing most developers into spawning heavy Playwright or Puppeteer containers that burn gigabytes of RAM per run.
2. **Outbound agency links aren't real URLs** — they are wrapped in `r.clutch.co/redirect?u=...` with layers of `utm_*` tracking parameters attached.
3. **The visible service list is truncated** — if you only scrape `.provider__services-list-item`, you miss the collapsed services hidden inside the focus chart tooltips.

You don't need a headless browser to solve any of these. Here is how to extract clean, structured Clutch.co agency data on **256 MB RAM** using Python, `impit`, and `BeautifulSoup`.

---

## Step 1: Use Browser-Grade TLS Fingerprinting (`impit`) Instead of Playwright

Clutch directory pages (`https://clutch.co/agencies/digital-marketing`, `https://clutch.co/it-services/artificial-intelligence`, etc.) server-render the full provider list directly inside HTML (`li.provider-list-item`). The main reason plain Python HTTP clients get blocked is TLS/HTTP2 fingerprinting, not missing JavaScript execution.

Using Apify's Rust-backed [`impit`](https://github.com/apify/impit) async client with Chrome TLS impersonation (plus proxy rotation for batch runs) fetches 50+ agency cards per request in a fraction of the RAM a browser requires:

```python
import asyncio
from impit import AsyncClient

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

async def fetch_clutch_page(url: str, proxy_url: str | None = None) -> str:
    kwargs = {"browser": "chrome", "timeout": 30.0, "follow_redirects": True}
    if proxy_url:
        kwargs["proxy"] = proxy_url
    async with AsyncClient(**kwargs) as client:
        resp = await client.get(url, headers=HEADERS)
        resp.raise_for_status()
        return resp.text
```

---

## Step 2: Unwrap `r.clutch.co/redirect` Links and Strip Tracking Parameters

Raw "Visit Website" links on Clutch look like `https://r.clutch.co/redirect?u=https%3A%2F%2Fexampleagency.com%2F%3Futm_source%3Dclutch...`. If you dump those straight into a CRM or enrichment workflow, domain-matching fails.

Parse the `u` query parameter, drop `utm_*` parameters, and normalize the root URL cleanly:

```python
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

def clean_website_url(href: str | None) -> str | None:
    if not href:
        return None
    href = href.strip()
    parsed = urlparse(href)
    target = href

    if "r.clutch.co" in parsed.netloc.lower():
        qs = parse_qs(parsed.query)
        u_vals = qs.get("u") or qs.get("url")
        if u_vals and u_vals[0]:
            target = u_vals[0].strip()

    t_parsed = urlparse(target)
    if t_parsed.scheme not in ("http", "https"):
        return target

    q_pairs = parse_qs(t_parsed.query, keep_blank_values=False)
    clean_q = {k: v for k, v in q_pairs.items() if not k.lower().startswith("utm_")}
    new_query = urlencode(clean_q, doseq=True)

    cleaned = urlunparse((
        t_parsed.scheme,
        t_parsed.netloc,
        t_parsed.path,
        t_parsed.params,
        new_query,
        "",
    ))
    return cleaned.rstrip("/") if t_parsed.path in ("", "/") and not new_query else cleaned
```

---

## Step 3: Extract the *Complete* Service-Focus Chart (Including Collapsed Services)

Each Clutch card renders a horizontal bar chart where **every** service focus slice stores its exact percentage inside `data-tooltip-content` on `span.provider__services-chart-item` (HTML-escaped!). Unescaping that attribute gives you the full 100% breakdown instead of only the first 2–3 visible labels:

```python
import html as html_lib
import re
from bs4 import BeautifulSoup

PCT_RE = re.compile(r"(\d+)\s*%\s*(.+)")

def parse_service_focus(card) -> list[dict]:
    services = []
    seen = set()

    for item in card.select(".provider__services-chart span.provider__services-chart-item"):
        raw_tip = item.get("data-tooltip-content") or item.get("title") or ""
        plain = BeautifulSoup(html_lib.unescape(str(raw_tip)), "lxml").get_text(" ", strip=True)
        m = PCT_RE.search(plain)
        if m:
            pct, svc = int(m.group(1)), m.group(2).strip()
            if svc and svc.lower() not in seen:
                seen.add(svc.lower())
                services.append({"service": svc, "sharePct": pct})
    return services
```

Combine that with `.provider__highlights-item.hourly-rate`, `.min-project-size`, `.employees-count`, `.location`, `data-type` (`Sponsor` vs organic `Directory`), and `a.sg-pagination-v2-next` for pagination — and you have a complete B2B agency extractor running comfortably in 256 MB of RAM.

---

## Hosted API + Ready-to-Use MCP Tool (`mcp.apify.com`)

If you'd rather skip proxy rotation, retry backoff, and HTML selector maintenance — or want to connect Clutch agency data directly to **Claude, Cursor, n8n, or Make** via MCP — I packaged this exact 256 MB `impit` extractor as a Pay-Per-Event Apify Actor:

- **Apify Store:** [Clutch.co B2B Agencies, Rates & Reviews Scraper (MCP Ready)](https://apify.com/iomz/clutch-agencies-mcp-scraper)
- **Built-in filters:** `includeSponsored: false`, `verifiedOnly: true`, `minRating`, `minReviews`, and `locationFilter`.
- **Source & Open Portfolio:** [github.com/iomzy/apify-mcp-portfolio](https://github.com/iomzy/apify-mcp-portfolio)

### Quick Python Call
```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("iomz/clutch-agencies-mcp-scraper").call(run_input={
    "categoryUrls": ["https://clutch.co/it-services/artificial-intelligence"],
    "maxAgenciesPerCategory": 50,
    "includeSponsored": False,
    "verifiedOnly": True,
    "minRating": 4.7,
    "minReviews": 10,
})
for agency in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(agency["companyName"], agency["hourlyRate"], agency["websiteUrl"])
```

### Use in Claude / Cursor via MCP
Connect `iomz/clutch-agencies-mcp-scraper` via `mcp.apify.com` and ask:
> *"Find 25 Premier Verified AI engineering agencies on Clutch (`it-services/artificial-intelligence`) with a 4.8+ rating and at least 15 reviews, exclude sponsored listings, and summarize their hourly rates, locations, and direct domains."*
