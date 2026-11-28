from __future__ import annotations

import asyncio
import datetime
from typing import Any
from urllib.parse import quote

import httpx
from apify import Actor

ETIMAD_API_URL = "https://tenders.etimad.sa/Tender/AllSupplierTendersForVisitorAsync"
TENDER_EVENT_NAME = "tender-result"


def transform_tender(t: dict[str, Any], scraped_at: str) -> dict[str, Any]:
    stid = t.get("tenderIdString")
    detail_url = (
        f"https://tenders.etimad.sa/Tender/DetailsForVisitor?STenderId={quote(str(stid))}"
        if stid
        else "https://tenders.etimad.sa/Tender/AllTendersForVisitor"
    )
    return {
        "tenderId": t.get("tenderId"),
        "referenceNumber": t.get("referenceNumber"),
        "tenderNumber": t.get("tenderNumber"),
        "tenderName": t.get("tenderName") or "",
        "tenderType": t.get("tenderTypeName"),
        "tenderStatus": t.get("tenderStatusName"),
        "agencyName": t.get("agencyName") or t.get("branchName"),
        "branchName": t.get("branchName"),
        "primaryActivity": t.get("tenderActivityName"),
        "bookletPriceSar": t.get("condetionalBookletPrice"),
        "financialFeesSar": t.get("financialFees"),
        "publishDate": t.get("submitionDate") or t.get("createdAt"),
        "inquiryDeadline": t.get("lastEnqueriesDate"),
        "submissionDeadline": t.get("lastOfferPresentationDate"),
        "offersOpeningDate": t.get("offersOpeningDate"),
        "remainingDays": t.get("remainingDays"),
        "insideKsa": t.get("insideKSA"),
        "detailUrl": detail_url,
        "scrapedAt": scraped_at,
    }


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        publish_date_id = int(inp.get("publishDateId") or 5)
        keyword_lc = str(inp.get("keywordFilter") or "").strip().lower()
        agency_lc = str(inp.get("agencyFilter") or "").strip().lower()
        max_tenders = max(1, int(inp.get("maxTenders") or 100))
        page_size = min(50, max(6, int(inp.get("pageSize") or 24)))

        proxy_url: str | None = None
        proxy_cfg = inp.get("proxyConfiguration")
        if isinstance(proxy_cfg, dict) and (proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")):
            pc = await Actor.create_proxy_configuration(actor_proxy_input=proxy_cfg)
            if pc:
                proxy_url = await pc.new_url()

        Actor.log.info(
            f"Starting Etimad scan: publishDateId={publish_date_id}, maxTenders={max_tenders}, pageSize={page_size}"
        )

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        total_available: int | None = None
        page = 1
        max_pages = max(20, (max_tenders // page_size) + 10)

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://tenders.etimad.sa/Tender/AllTendersForVisitor",
        }

        async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True, proxy=proxy_url) as client:
            while total_pushed < max_tenders and page <= max_pages:
                if page > 1:
                    await asyncio.sleep(0.6)

                params = {
                    "PageSize": page_size,
                    "PublishDateId": publish_date_id,
                    "pageNumber": page,
                }
                resp = None
                for attempt in range(4):
                    try:
                        r = await client.get(ETIMAD_API_URL, params=params)
                        if r.status_code == 200 and r.text.strip().startswith("{"):
                            resp = r
                            break
                        if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                            await asyncio.sleep((1.5 ** attempt) + 0.5)
                            continue
                        Actor.log.warning(f"Etimad returned HTTP {r.status_code} on page {page}")
                        break
                    except (httpx.TimeoutException, httpx.TransportError) as exc:
                        if attempt < 3:
                            await asyncio.sleep((1.5 ** attempt) + 0.5)
                            continue
                        Actor.log.warning(f"Etimad network error on page {page}: {exc}")
                        break

                if resp is None:
                    break

                payload = resp.json()
                if total_available is None:
                    total_available = payload.get("totalCount")
                items = payload.get("data") or []
                if not items:
                    break

                matched: list[dict[str, Any]] = []
                for raw_t in items:
                    rec = transform_tender(raw_t, scraped_at)
                    if agency_lc:
                        ablob = f"{rec.get('agencyName') or ''} {rec.get('branchName') or ''}".lower()
                        if agency_lc not in ablob:
                            continue
                    if keyword_lc:
                        kblob = f"{rec.get('tenderName') or ''} {rec.get('agencyName') or ''} {rec.get('primaryActivity') or ''}".lower()
                        if keyword_lc not in kblob:
                            continue
                    matched.append(rec)

                rem = max_tenders - total_pushed
                matched = matched[:rem]
                if matched:
                    charge_res = await Actor.push_data(matched, charged_event_name=TENDER_EVENT_NAME)
                    total_pushed += len(matched)
                    Actor.log.info(
                        f"Page {page}: pushed {len(matched)} tenders (running total: {total_pushed}/{total_available})"
                    )
                    if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                        Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                        break

                if len(items) < page_size:
                    break
                page += 1

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "publishDateId": publish_date_id,
                "totalAvailable": total_available,
                "totalTendersPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Pushed {total_pushed} Etimad Saudi tenders.")
