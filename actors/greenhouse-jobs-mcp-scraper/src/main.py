from __future__ import annotations

import asyncio
import datetime
import html
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from apify import Actor

API_BASE = "https://boards-api.greenhouse.io/v1/boards"
JOB_EVENT_NAME = "job-result"
HTML_TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")
REMOTE_RE = re.compile(r"\b(remote|distributed|work from home|wfh|anywhere)\b", re.IGNORECASE)


def normalize_board_slug(raw: str) -> str | None:
    """Normalize a bare Greenhouse board token or full Greenhouse URL to a clean slug."""
    val = (raw or "").strip()
    if not val:
        return None
    if "://" in val or val.startswith("boards.") or val.startswith("job-boards."):
        if "://" not in val:
            val = "https://" + val
        parsed = urlparse(val)
        parts = [p for p in parsed.path.split("/") if p]
        if not parts:
            return None
        # Handle boards-api.greenhouse.io/v1/boards/{slug}/jobs
        if "boards" in parts:
            idx = parts.index("boards")
            if idx + 1 < len(parts):
                return parts[idx + 1].strip().lower()
        # Handle boards.greenhouse.io/{slug} or job-boards.greenhouse.io/{slug}/jobs/...
        if parts[0].lower() == "embed" and len(parts) > 1:
            return parts[1].strip().lower()
        return parts[0].strip().lower()
    return val.strip("/").lower()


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
    unescaped = html.unescape(raw_html)
    text = HTML_TAG_RE.sub(" ", unescaped)
    text = WHITESPACE_RE.sub(" ", text).strip()
    return text or None


def detect_remote(job: dict[str, Any], location_name: str, offices: list[str]) -> bool:
    haystack = " ".join([
        location_name or "",
        job.get("title") or "",
        " ".join(offices),
    ])
    if REMOTE_RE.search(haystack):
        return True
    for meta in job.get("metadata") or []:
        if not isinstance(meta, dict):
            continue
        m_name = str(meta.get("name") or "")
        m_val = str(meta.get("value") or "")
        if "remote" in m_name.lower() and m_val.lower() in ("true", "yes", "remote", "1"):
            return True
        if REMOTE_RE.search(m_val):
            return True
    return False


def transform_job(
    slug: str,
    job: dict[str, Any],
    include_content: bool,
    scraped_at: str,
) -> dict[str, Any]:
    loc_obj = job.get("location")
    location_name = loc_obj.get("name") if isinstance(loc_obj, dict) else (loc_obj or None)

    departments = [
        d.get("name")
        for d in (job.get("departments") or [])
        if isinstance(d, dict) and d.get("name")
    ]
    offices = [
        o.get("name")
        for o in (job.get("offices") or [])
        if isinstance(o, dict) and o.get("name")
    ]
    primary_dept = departments[0] if departments else None
    is_remote = detect_remote(job, location_name or "", offices)

    raw_html = job.get("content") if include_content else None
    desc_text = strip_html(raw_html) if include_content and raw_html else None

    return {
        "jobId": job.get("id"),
        "internalJobId": job.get("internal_job_id"),
        "requisitionId": job.get("requisition_id"),
        "companySlug": slug,
        "companyName": job.get("company_name"),
        "title": job.get("title") or "",
        "primaryDepartment": primary_dept,
        "departments": departments,
        "location": location_name,
        "offices": offices,
        "isRemote": is_remote,
        "firstPublished": job.get("first_published"),
        "updatedAt": job.get("updated_at"),
        "applicationDeadline": job.get("application_deadline"),
        "language": job.get("language"),
        "jobUrl": job.get("absolute_url") or f"https://job-boards.greenhouse.io/{slug}/jobs/{job.get('id')}",
        "descriptionText": desc_text,
        "descriptionHtml": html.unescape(raw_html) if include_content and raw_html else None,
        "scrapedAt": scraped_at,
    }


def matches_filters(
    rec: dict[str, Any],
    keyword_lc: str,
    match_kw_in_desc: bool,
    dept_lc: str,
    loc_lc: str,
    remote_only: bool,
    cutoff_dt: datetime.datetime | None,
) -> bool:
    if remote_only and not rec["isRemote"]:
        return False
    if dept_lc:
        dept_blob = " ".join(rec["departments"]).lower()
        if dept_lc not in dept_blob:
            return False
    if loc_lc:
        loc_blob = " ".join([rec["location"] or "", *rec["offices"]]).lower()
        if loc_lc not in loc_blob:
            return False
    if keyword_lc:
        parts = [rec["title"] or "", " ".join(rec["departments"])]
        if match_kw_in_desc and rec.get("descriptionText"):
            parts.append(rec["descriptionText"])
        if keyword_lc not in " ".join(parts).lower():
            return False
    if cutoff_dt is not None:
        pub_dt = parse_iso_dt(rec.get("firstPublished")) or parse_iso_dt(rec.get("updatedAt"))
        if pub_dt is None or pub_dt < cutoff_dt:
            return False
    return True


async def fetch_board_jobs(
    client: httpx.AsyncClient,
    slug: str,
    include_content: bool,
) -> tuple[str, list[dict[str, Any]] | None, str | None]:
    url = f"{API_BASE}/{slug}/jobs"
    params = {"content": "true"} if include_content else None

    for attempt in range(4):
        try:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                payload = resp.json()
                jobs = payload.get("jobs")
                if not isinstance(jobs, list):
                    return slug, [], None
                # When content=false, Greenhouse omits departments from /jobs;
                # enrich cleanly via the lightweight /departments endpoint.
                if not include_content and jobs:
                    try:
                        dept_resp = await client.get(f"{API_BASE}/{slug}/departments")
                        if dept_resp.status_code == 200:
                            dept_map: dict[int, list[dict[str, str]]] = {}
                            for dept in (dept_resp.json().get("departments") or []):
                                dname = dept.get("name")
                                if not dname:
                                    continue
                                for j in (dept.get("jobs") or []):
                                    jid = j.get("id")
                                    if jid is not None:
                                        dept_map.setdefault(jid, []).append({"name": dname})
                            for j in jobs:
                                if not j.get("departments") and j.get("id") in dept_map:
                                    j["departments"] = dept_map[j["id"]]
                    except Exception:
                        pass
                return slug, jobs, None
            if resp.status_code == 404:
                return slug, None, f"Board token '{slug}' not found on Greenhouse (HTTP 404)"
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                wait_s = (1.5 ** attempt) + 0.5
                Actor.log.warning(
                    f"HTTP {resp.status_code} on board '{slug}', retrying in {wait_s:.1f}s..."
                )
                await asyncio.sleep(wait_s)
                continue
            return slug, None, f"Unexpected HTTP {resp.status_code} for board '{slug}'"
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            if attempt < 3:
                wait_s = (1.5 ** attempt) + 0.5
                Actor.log.warning(f"Network error on board '{slug}': {exc}; retrying in {wait_s:.1f}s...")
                await asyncio.sleep(wait_s)
                continue
            return slug, None, f"Network error on board '{slug}': {exc}"
    return slug, None, f"Failed after retries on board '{slug}'"


async def main() -> None:
    async with Actor:
        actor_input = await Actor.get_input() or {}

        raw_slugs = actor_input.get("companySlugs") or []
        if isinstance(raw_slugs, str):
            raw_slugs = [s.strip() for s in raw_slugs.split(",") if s.strip()]

        slugs: list[str] = []
        seen: set[str] = set()
        for raw in raw_slugs:
            norm = normalize_board_slug(str(raw))
            if norm and norm not in seen:
                seen.add(norm)
                slugs.append(norm)

        if not slugs:
            Actor.log.warning("No valid companySlugs provided in input; exiting cleanly.")
            return

        keyword_lc = str(actor_input.get("keywordFilter") or "").strip().lower()
        match_kw_in_desc = bool(actor_input.get("matchKeywordInDescription", False))
        dept_lc = str(actor_input.get("departmentFilter") or "").strip().lower()
        loc_lc = str(actor_input.get("locationFilter") or "").strip().lower()
        remote_only = bool(actor_input.get("remoteOnly", False))
        posted_within_days = int(actor_input.get("postedWithinDays") or 0)
        include_content = bool(actor_input.get("includeContent", False))
        max_per_company = max(1, int(actor_input.get("maxJobsPerCompany") or 100))
        max_total_jobs = max(1, int(actor_input.get("maxTotalJobs") or 500))
        concurrency = min(10, max(1, int(actor_input.get("concurrency") or 5)))

        cutoff_dt: datetime.datetime | None = None
        if posted_within_days > 0:
            cutoff_dt = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=posted_within_days)

        proxy_url: str | None = None
        proxy_cfg = actor_input.get("proxyConfiguration")
        if isinstance(proxy_cfg, dict) and (proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")):
            proxy_configuration = await Actor.create_proxy_configuration(actor_proxy_input=proxy_cfg)
            if proxy_configuration:
                proxy_url = await proxy_configuration.new_url()

        Actor.log.info(
            f"Starting Greenhouse scan for {len(slugs)} board(s): {slugs} | "
            f"includeContent={include_content}, postedWithinDays={posted_within_days}, remoteOnly={remote_only}"
        )

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        sem = asyncio.Semaphore(concurrency)
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; GreenhouseJobsMCP/0.1; +https://apify.com)",
            "Accept": "application/json",
        }

        async def _guarded_fetch(client: httpx.AsyncClient, slug: str):
            async with sem:
                return await fetch_board_jobs(client, slug, include_content)

        total_pushed = 0
        boards_ok = 0
        boards_failed = 0
        limit_reached = False

        async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True, proxy=proxy_url) as client:
            tasks = [asyncio.create_task(_guarded_fetch(client, slug)) for slug in slugs]
            for coro in asyncio.as_completed(tasks):
                slug, jobs, err = await coro
                if err:
                    boards_failed += 1
                    Actor.log.warning(err)
                    continue

                boards_ok += 1
                assert jobs is not None
                matched_batch: list[dict[str, Any]] = []
                for raw_job in jobs:
                    rec = transform_job(slug, raw_job, include_content, scraped_at)
                    if not matches_filters(
                        rec, keyword_lc, match_kw_in_desc, dept_lc, loc_lc, remote_only, cutoff_dt
                    ):
                        continue
                    matched_batch.append(rec)

                # Sort newest-first so maxJobsPerCompany always returns the freshest openings
                epoch = datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
                matched_batch.sort(
                    key=lambda r: parse_iso_dt(r.get("firstPublished")) or parse_iso_dt(r.get("updatedAt")) or epoch,
                    reverse=True,
                )
                matched_batch = matched_batch[:max_per_company]

                remaining_quota = max_total_jobs - total_pushed
                if remaining_quota <= 0:
                    limit_reached = True
                    break
                if len(matched_batch) > remaining_quota:
                    matched_batch = matched_batch[:remaining_quota]

                if matched_batch:
                    charge_res = await Actor.push_data(matched_batch, charged_event_name=JOB_EVENT_NAME)
                    total_pushed += len(matched_batch)
                    Actor.log.info(
                        f"Board '{slug}': fetched {len(jobs)} total jobs, pushed {len(matched_batch)} matched jobs "
                        f"(running total: {total_pushed})"
                    )
                    if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                        Actor.log.info("Pay-Per-Event max charge limit reached; stopping cleanly.")
                        limit_reached = True
                        break
                else:
                    Actor.log.info(f"Board '{slug}': fetched {len(jobs)} total jobs, 0 matched filters.")

                if total_pushed >= max_total_jobs:
                    limit_reached = True
                    break

            if limit_reached:
                for t in tasks:
                    if not t.done():
                        t.cancel()

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "boardsRequested": len(slugs),
                "boardsSucceeded": boards_ok,
                "boardsFailed": boards_failed,
                "totalJobsPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(
            f"Done! Boards OK={boards_ok}, Failed={boards_failed}, Total Jobs Pushed={total_pushed}."
        )
