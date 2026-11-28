from __future__ import annotations

import asyncio
import datetime
import html
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from apify import Actor

ASHBY_API = "https://api.ashbyhq.com/posting-api/job-board"
LEVER_API = "https://api.lever.co/v0/postings"
JOB_EVENT_NAME = "job-result"
HTML_TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")
REMOTE_RE = re.compile(r"\b(remote|distributed|work from home|wfh|anywhere)\b", re.IGNORECASE)


def normalize_slug(raw: str) -> str | None:
    val = (raw or "").strip()
    if not val:
        return None
    if "://" in val or val.startswith("jobs.") or val.startswith("api."):
        if "://" not in val:
            val = "https://" + val
        parsed = urlparse(val)
        parts = [p for p in parsed.path.split("/") if p]
        if not parts:
            return None
        for marker in ("job-board", "postings"):
            if marker in parts:
                idx = parts.index(marker)
                if idx + 1 < len(parts):
                    return parts[idx + 1].strip()
        return parts[0].strip()
    return val.strip("/")


def parse_iso_dt(dt_str: str | None) -> datetime.datetime | None:
    if not dt_str:
        return None
    try:
        dt = datetime.datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.astimezone(datetime.timezone.utc)
    except ValueError:
        return None


def strip_html(raw_html: str | None) -> str | None:
    if not raw_html:
        return None
    text = HTML_TAG_RE.sub(" ", html.unescape(raw_html))
    text = WHITESPACE_RE.sub(" ", text).strip()
    return text or None


def transform_ashby_job(slug: str, job: dict[str, Any], include_content: bool, scraped_at: str) -> dict[str, Any]:
    loc = job.get("location")
    sec_locs = [
        (s.get("location") if isinstance(s, dict) else str(s))
        for s in (job.get("secondaryLocations") or [])
        if s
    ]
    addr = job.get("address") or {}
    postal = addr.get("postalAddress") if isinstance(addr, dict) else {}
    country = postal.get("addressCountry") if isinstance(postal, dict) else None
    workplace = job.get("workplaceType")
    is_remote = bool(job.get("isRemote")) or (
        isinstance(workplace, str) and "remote" in workplace.lower()
    ) or bool(REMOTE_RE.search(" ".join([str(loc or ""), str(job.get("title") or ""), " ".join(sec_locs)])))

    desc_html = job.get("descriptionHtml") if include_content else None
    desc_text = (job.get("descriptionPlain") or strip_html(desc_html)) if include_content else None

    return {
        "atsProvider": "ashby",
        "companySlug": slug,
        "jobId": str(job.get("id") or ""),
        "title": job.get("title") or "",
        "department": job.get("department"),
        "team": job.get("team"),
        "employmentType": job.get("employmentType"),
        "location": loc,
        "secondaryLocations": sec_locs,
        "country": country,
        "workplaceType": workplace,
        "isRemote": is_remote,
        "publishedAt": job.get("publishedAt"),
        "jobUrl": job.get("jobUrl") or f"https://jobs.ashbyhq.com/{slug}/{job.get('id')}",
        "applyUrl": job.get("applyUrl"),
        "descriptionText": desc_text,
        "descriptionHtml": desc_html,
        "scrapedAt": scraped_at,
    }


def transform_lever_job(slug: str, job: dict[str, Any], include_content: bool, scraped_at: str) -> dict[str, Any]:
    cats = job.get("categories") or {}
    loc = cats.get("location")
    all_locs = [str(x) for x in (cats.get("allLocations") or []) if x and x != loc]
    workplace = job.get("workplaceType")
    created_ms = job.get("createdAt")
    pub_iso = None
    if isinstance(created_ms, (int, float)) and created_ms > 0:
        pub_iso = datetime.datetime.fromtimestamp(created_ms / 1000.0, tz=datetime.timezone.utc).isoformat()

    is_remote = (
        isinstance(workplace, str) and "remote" in workplace.lower()
    ) or bool(REMOTE_RE.search(" ".join([str(loc or ""), str(job.get("text") or ""), " ".join(all_locs)])))

    desc_html = job.get("description") if include_content else None
    desc_text = (job.get("descriptionPlain") or strip_html(desc_html)) if include_content else None

    return {
        "atsProvider": "lever",
        "companySlug": slug,
        "jobId": str(job.get("id") or ""),
        "title": job.get("text") or "",
        "department": cats.get("department"),
        "team": cats.get("team"),
        "employmentType": cats.get("commitment"),
        "location": loc,
        "secondaryLocations": all_locs,
        "country": job.get("country"),
        "workplaceType": workplace,
        "isRemote": is_remote,
        "publishedAt": pub_iso,
        "jobUrl": job.get("hostedUrl") or f"https://jobs.lever.co/{slug}/{job.get('id')}",
        "applyUrl": job.get("applyUrl"),
        "descriptionText": desc_text,
        "descriptionHtml": desc_html,
        "scrapedAt": scraped_at,
    }


def matches_filters(
    rec: dict[str, Any],
    keyword_lc: str,
    dept_lc: str,
    loc_lc: str,
    remote_only: bool,
    cutoff_dt: datetime.datetime | None,
) -> bool:
    if remote_only and not rec["isRemote"]:
        return False
    if dept_lc:
        blob = " ".join([str(rec.get("department") or ""), str(rec.get("team") or "")]).lower()
        if dept_lc not in blob:
            return False
    if loc_lc:
        blob = " ".join([
            str(rec.get("location") or ""),
            str(rec.get("country") or ""),
            " ".join(rec.get("secondaryLocations") or []),
        ]).lower()
        if loc_lc not in blob:
            return False
    if keyword_lc:
        blob = " ".join([
            str(rec.get("title") or ""),
            str(rec.get("department") or ""),
            str(rec.get("team") or ""),
        ]).lower()
        if keyword_lc not in blob:
            return False
    if cutoff_dt is not None:
        pub = parse_iso_dt(rec.get("publishedAt"))
        if pub is None or pub < cutoff_dt:
            return False
    return True


async def fetch_board(
    client: httpx.AsyncClient,
    provider: str,
    slug: str,
) -> tuple[str, str, list[dict[str, Any]] | None, str | None]:
    url = f"{ASHBY_API}/{slug}" if provider == "ashby" else f"{LEVER_API}/{slug}?mode=json"
    for attempt in range(4):
        try:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                if provider == "ashby":
                    jobs = data.get("jobs") if isinstance(data, dict) else []
                else:
                    jobs = data if isinstance(data, list) else []
                return provider, slug, jobs or [], None
            if resp.status_code == 404:
                return provider, slug, None, f"{provider.title()} board '{slug}' not found (HTTP 404)"
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                await asyncio.sleep((1.5 ** attempt) + 0.5)
                continue
            return provider, slug, None, f"HTTP {resp.status_code} on {provider} board '{slug}'"
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            if attempt < 3:
                await asyncio.sleep((1.5 ** attempt) + 0.5)
                continue
            return provider, slug, None, f"Network error on {provider} '{slug}': {exc}"
    return provider, slug, None, f"Retries exhausted for {provider} '{slug}'"


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        targets: list[tuple[str, str]] = []
        seen: set[tuple[str, str]] = set()
        for provider, key in (("ashby", "ashbySlugs"), ("lever", "leverSlugs")):
            raw_list = inp.get(key) or []
            if isinstance(raw_list, str):
                raw_list = [s.strip() for s in raw_list.split(",") if s.strip()]
            for item in raw_list:
                slug = normalize_slug(str(item))
                if slug and (provider, slug.lower()) not in seen:
                    seen.add((provider, slug.lower()))
                    targets.append((provider, slug))

        if not targets:
            Actor.log.warning("No ashbySlugs or leverSlugs provided; exiting cleanly.")
            return

        keyword_lc = str(inp.get("keywordFilter") or "").strip().lower()
        dept_lc = str(inp.get("departmentFilter") or "").strip().lower()
        loc_lc = str(inp.get("locationFilter") or "").strip().lower()
        remote_only = bool(inp.get("remoteOnly", False))
        posted_within_days = int(inp.get("postedWithinDays") or 0)
        include_content = bool(inp.get("includeContent", False))
        max_per_board = max(1, int(inp.get("maxJobsPerBoard") or 100))
        max_total = max(1, int(inp.get("maxTotalJobs") or 500))
        concurrency = min(10, max(1, int(inp.get("concurrency") or 5)))

        cutoff_dt = (
            datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=posted_within_days)
            if posted_within_days > 0
            else None
        )

        proxy_url: str | None = None
        proxy_cfg = inp.get("proxyConfiguration")
        if isinstance(proxy_cfg, dict) and (proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")):
            pc = await Actor.create_proxy_configuration(actor_proxy_input=proxy_cfg)
            if pc:
                proxy_url = await pc.new_url()

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        sem = asyncio.Semaphore(concurrency)
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; AshbyLeverJobsMCP/0.1; +https://apify.com)",
            "Accept": "application/json",
        }

        async def _guarded(client: httpx.AsyncClient, prov: str, slug: str):
            async with sem:
                return await fetch_board(client, prov, slug)

        total_pushed = 0
        boards_ok = 0
        boards_failed = 0
        epoch = datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)

        async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True, proxy=proxy_url) as client:
            tasks = [asyncio.create_task(_guarded(client, p, s)) for p, s in targets]
            for coro in asyncio.as_completed(tasks):
                prov, slug, raw_jobs, err = await coro
                if err:
                    boards_failed += 1
                    Actor.log.warning(err)
                    continue

                boards_ok += 1
                assert raw_jobs is not None
                matched: list[dict[str, Any]] = []
                for rj in raw_jobs:
                    rec = (
                        transform_ashby_job(slug, rj, include_content, scraped_at)
                        if prov == "ashby"
                        else transform_lever_job(slug, rj, include_content, scraped_at)
                    )
                    if matches_filters(rec, keyword_lc, dept_lc, loc_lc, remote_only, cutoff_dt):
                        matched.append(rec)

                matched.sort(key=lambda r: parse_iso_dt(r.get("publishedAt")) or epoch, reverse=True)
                matched = matched[:max_per_board]

                rem = max_total - total_pushed
                if rem <= 0:
                    break
                matched = matched[:rem]

                if matched:
                    charge_res = await Actor.push_data(matched, charged_event_name=JOB_EVENT_NAME)
                    total_pushed += len(matched)
                    Actor.log.info(f"[{prov}] '{slug}': {len(raw_jobs)} total, pushed {len(matched)} (running total: {total_pushed})")
                    if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                        Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                        break
                else:
                    Actor.log.info(f"[{prov}] '{slug}': {len(raw_jobs)} total, 0 matched filters.")

                if total_pushed >= max_total:
                    break

            for t in tasks:
                if not t.done():
                    t.cancel()

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "boardsRequested": len(targets),
                "boardsSucceeded": boards_ok,
                "boardsFailed": boards_failed,
                "totalJobsPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Boards OK={boards_ok}, Failed={boards_failed}, Total Pushed={total_pushed}.")
