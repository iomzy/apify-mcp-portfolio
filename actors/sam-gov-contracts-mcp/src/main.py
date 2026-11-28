from __future__ import annotations

import asyncio
import datetime
import html
import re
from typing import Any

import httpx
from apify import Actor

SAM_SEARCH_URL = "https://sam.gov/api/prod/sgs/v1/search/"
CONTRACT_EVENT_NAME = "contract-result"
HTML_TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def clean_text(raw: str | None) -> str | None:
    if not raw:
        return None
    t = HTML_TAG_RE.sub(" ", html.unescape(raw))
    t = WS_RE.sub(" ", t).strip()
    return t or None


def transform_opp(item: dict[str, Any], scraped_at: str) -> dict[str, Any]:
    nid = str(item.get("_id") or "")
    type_obj = item.get("type") or {}
    award = item.get("award") or {}
    awardee = award.get("awardee") if isinstance(award, dict) else {}

    dept = None
    sub_tier = None
    office = None
    office_loc = None
    for org in (item.get("organizationHierarchy") or []):
        if not isinstance(org, dict):
            continue
        otype = str(org.get("type") or "").upper()
        oname = org.get("name")
        if otype == "DEPARTMENT" and not dept:
            dept = oname
        elif otype in ("AGENCY", "SUB-TIER") and not sub_tier:
            sub_tier = oname
        elif otype == "OFFICE" and not office:
            office = oname
            addr = org.get("address") or {}
            if isinstance(addr, dict):
                parts = [addr.get("city"), addr.get("state"), addr.get("country")]
                office_loc = ", ".join(str(p) for p in parts if p) or None

    descs = item.get("descriptions") or []
    desc_text = None
    for d in descs:
        if isinstance(d, dict) and d.get("content"):
            desc_text = clean_text(str(d["content"]))
            if desc_text:
                break

    return {
        "noticeId": nid,
        "solicitationNumber": item.get("solicitationNumber"),
        "title": item.get("title") or "",
        "noticeTypeCode": type_obj.get("code") if isinstance(type_obj, dict) else None,
        "noticeType": type_obj.get("value") if isinstance(type_obj, dict) else None,
        "isActive": bool(item.get("isActive", False)),
        "isCanceled": bool(item.get("isCanceled", False)),
        "publishDate": item.get("publishDate"),
        "modifiedDate": item.get("modifiedDate"),
        "responseDate": item.get("responseDate"),
        "responseTimeZone": item.get("responseTimeZone"),
        "department": dept,
        "subTier": sub_tier,
        "office": office,
        "officeLocation": office_loc,
        "awardeeName": awardee.get("name") if isinstance(awardee, dict) else None,
        "awardeeUei": awardee.get("ueiSAM") if isinstance(awardee, dict) else None,
        "descriptionText": desc_text,
        "samUrl": f"https://sam.gov/opp/{nid}/view" if nid else "https://sam.gov/search/?index=opp",
        "scrapedAt": scraped_at,
    }


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        keyword = str(inp.get("keyword") or "").strip()
        active_only = bool(inp.get("activeOnly", True))
        notice_type = str(inp.get("noticeType") or "").strip().lower()
        sort_by = str(inp.get("sortBy") or "-modifiedDate").strip()
        max_results = max(1, int(inp.get("maxResults") or 100))

        Actor.log.info(
            f"Searching SAM.gov opportunities: keyword={keyword!r}, activeOnly={active_only}, "
            f"noticeType={notice_type!r}, maxResults={max_results}"
        )

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        total_available: int | None = None
        page = 0
        page_size = min(100, max_results)

        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; SamGovContractsMCP/0.1; +https://apify.com)",
            "Accept": "application/hal+json, application/json",
        }

        async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
            while total_pushed < max_results:
                remaining = max_results - total_pushed
                size = min(page_size, remaining)
                params: dict[str, Any] = {
                    "index": "opp",
                    "page": page,
                    "size": size,
                    "mode": "search",
                    "responseType": "json",
                    "sort": sort_by,
                }
                if active_only:
                    params["is_active"] = "true"
                if keyword:
                    params["q"] = keyword
                    params["qMode"] = "ALL"
                if notice_type:
                    params["type"] = notice_type

                resp = None
                for attempt in range(4):
                    try:
                        r = await client.get(SAM_SEARCH_URL, params=params)
                        if r.status_code == 200:
                            resp = r
                            break
                        if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                            await asyncio.sleep((1.5 ** attempt) + 0.5)
                            continue
                        Actor.log.error(f"SAM.gov returned HTTP {r.status_code}: {r.text[:300]}")
                        break
                    except (httpx.TimeoutException, httpx.TransportError) as exc:
                        if attempt < 3:
                            await asyncio.sleep((1.5 ** attempt) + 0.5)
                            continue
                        Actor.log.error(f"SAM.gov network error: {exc}")
                        break

                if resp is None:
                    break

                data = resp.json()
                page_info = data.get("page") or {}
                if total_available is None:
                    total_available = page_info.get("totalElements")
                results = ((data.get("_embedded") or {}).get("results")) or []
                if not results:
                    break

                batch = [transform_opp(it, scraped_at) for it in results][:remaining]
                if batch:
                    charge_res = await Actor.push_data(batch, charged_event_name=CONTRACT_EVENT_NAME)
                    total_pushed += len(batch)
                    Actor.log.info(
                        f"Page {page}: pushed {len(batch)} contracts (running total: {total_pushed}/{total_available})"
                    )
                    if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                        Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                        break

                total_pages = page_info.get("totalPages")
                page += 1
                if (isinstance(total_pages, int) and page >= total_pages) or len(results) < size:
                    break

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "keyword": keyword,
                "activeOnly": active_only,
                "totalAvailable": total_available,
                "totalContractsPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Pushed {total_pushed} SAM.gov contract opportunities.")
