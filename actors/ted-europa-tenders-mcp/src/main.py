from __future__ import annotations

import asyncio
import datetime
from typing import Any

import httpx
from apify import Actor

TED_SEARCH_URL = "https://api.ted.europa.eu/v3/notices/search"
TENDER_EVENT_NAME = "tender-result"
DEFAULT_FIELDS = [
    "publication-number",
    "publication-date",
    "notice-title",
    "buyer-name",
    "buyer-country",
    "classification-cpv",
    "contract-nature",
    "notice-type",
    "deadline-receipt-tender-date-lot",
]


def pick_lang_value(val: Any, preferred_lang: str) -> str | None:
    if val is None:
        return None
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        for item in val:
            picked = pick_lang_value(item, preferred_lang)
            if picked:
                return picked
        return None
    if isinstance(val, dict):
        for lang in (preferred_lang, "eng", "deu", "fra"):
            if lang in val and val[lang]:
                return pick_lang_value(val[lang], preferred_lang)
        for v in val.values():
            picked = pick_lang_value(v, preferred_lang)
            if picked:
                return picked
    return None


def as_str_list(val: Any) -> list[str]:
    if val is None:
        return []
    if isinstance(val, str):
        return [val]
    if isinstance(val, list):
        return [str(x) for x in val if x is not None]
    return [str(val)]


def build_query(cpv_codes: list[str], countries: list[str], published_after: str, expert_query: str) -> str:
    if expert_query.strip():
        return expert_query.strip()
    clauses: list[str] = []
    clean_cpv = [c.strip() for c in cpv_codes if c and c.strip()]
    if clean_cpv:
        clauses.append("(" + " OR ".join(f"classification-cpv = {c}" for c in clean_cpv) + ")")
    clean_countries = [c.strip().upper() for c in countries if c and c.strip()]
    if clean_countries:
        clauses.append("(" + " OR ".join(f"buyer-country = {c}" for c in clean_countries) + ")")
    if published_after.strip():
        date_val = published_after.strip().replace("-", "")
        clauses.append(f"publication-date >= {date_val}")
    else:
        default_since = (
            datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=30)
        ).strftime("%Y%m%d")
        clauses.append(f"publication-date >= {default_since}")
    return " AND ".join(clauses)


def transform_notice(n: dict[str, Any], preferred_lang: str, scraped_at: str) -> dict[str, Any]:
    pub_num = str(n.get("publication-number") or "")
    links = n.get("links") or {}
    html_links = links.get("html") if isinstance(links, dict) else {}
    xml_links = links.get("xml") if isinstance(links, dict) else {}
    pdf_links = links.get("pdf") if isinstance(links, dict) else {}

    notice_url = (
        pick_lang_value(html_links, preferred_lang.upper())
        or pick_lang_value(html_links, "ENG")
        or f"https://ted.europa.eu/en/notice/-/detail/{pub_num}"
    )

    return {
        "publicationNumber": pub_num,
        "publicationDate": n.get("publication-date"),
        "noticeType": n.get("notice-type"),
        "title": pick_lang_value(n.get("notice-title"), preferred_lang),
        "buyerName": pick_lang_value(n.get("buyer-name"), preferred_lang),
        "buyerCountries": as_str_list(n.get("buyer-country")),
        "cpvCodes": as_str_list(n.get("classification-cpv")),
        "contractNature": as_str_list(n.get("contract-nature")),
        "submissionDeadlines": as_str_list(n.get("deadline-receipt-tender-date-lot")),
        "noticeUrl": notice_url,
        "xmlUrl": pick_lang_value(xml_links, "MUL") or pick_lang_value(xml_links, preferred_lang.upper()),
        "pdfUrl": pick_lang_value(pdf_links, preferred_lang.upper()) or pick_lang_value(pdf_links, "ENG"),
        "scrapedAt": scraped_at,
    }


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        cpv_codes = inp.get("cpvCodes") or []
        countries = inp.get("countries") or []
        published_after = str(inp.get("publishedAfter") or "")
        expert_query = str(inp.get("expertQuery") or "")
        preferred_lang = str(inp.get("preferredLanguage") or "eng").strip().lower()
        max_results = max(1, int(inp.get("maxResults") or 100))

        query = build_query(cpv_codes, countries, published_after, expert_query)
        Actor.log.info(f"Running TED Europa v3 search: query={query!r}, maxResults={max_results}")

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        total_available: int | None = None
        page = 1
        page_size = min(100, max_results)
        iteration_token: str | None = None

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "TedEuropaTendersMCP/0.1 (+https://apify.com)",
        }

        async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
            while total_pushed < max_results:
                remaining = max_results - total_pushed
                limit = min(page_size, remaining)
                body: dict[str, Any] = {
                    "query": query,
                    "fields": DEFAULT_FIELDS,
                    "limit": limit,
                    "paginationMode": "ITERATION",
                }
                if iteration_token:
                    body["iterationNextToken"] = iteration_token

                resp = None
                for attempt in range(4):
                    try:
                        r = await client.post(TED_SEARCH_URL, json=body)
                        if r.status_code == 200:
                            resp = r
                            break
                        if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                            await asyncio.sleep((1.5 ** attempt) + 0.5)
                            continue
                        Actor.log.error(f"TED API returned HTTP {r.status_code}: {r.text[:400]}")
                        break
                    except (httpx.TimeoutException, httpx.TransportError) as exc:
                        if attempt < 3:
                            await asyncio.sleep((1.5 ** attempt) + 0.5)
                            continue
                        Actor.log.error(f"TED API network error: {exc}")
                        break

                if resp is None:
                    break

                data = resp.json()
                if total_available is None:
                    total_available = data.get("totalNoticeCount")
                notices = data.get("notices") or []
                if not notices:
                    break

                batch = [transform_notice(n, preferred_lang, scraped_at) for n in notices][:remaining]
                if batch:
                    charge_res = await Actor.push_data(batch, charged_event_name=TENDER_EVENT_NAME)
                    total_pushed += len(batch)
                    Actor.log.info(
                        f"Page {page}: pushed {len(batch)} notices (running total: {total_pushed}/{total_available})"
                    )
                    if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                        Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                        break

                iteration_token = data.get("iterationNextToken")
                if not iteration_token or len(notices) < limit:
                    break
                page += 1

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "query": query,
                "totalAvailable": total_available,
                "totalNoticesPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Pushed {total_pushed} TED Europa notices.")
