from __future__ import annotations

import asyncio
import datetime
from typing import Any

import httpx
from apify import Actor

CF_OCDS_URL = "https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search"
FTS_OCDS_URL = "https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages"
TENDER_EVENT_NAME = "tender-result"


def _pick_stage(tags: list[str], tender_status: str | None) -> str:
    tag_set = {str(t).lower() for t in (tags or [])}
    if "award" in tag_set or "awardupdate" in tag_set:
        return "award"
    if "tender" in tag_set or "tenderupdate" in tag_set:
        return "tender"
    if "planning" in tag_set or "planningupdate" in tag_set:
        return "planning"
    if tender_status:
        st = tender_status.lower()
        if st in ("complete", "awarded"):
            return "award"
        if st in ("active", "open"):
            return "tender"
        if st in ("planned", "planning"):
            return "planning"
    return (tags[0] if tags else "tender")


def _extract_value(rel: dict[str, Any]) -> tuple[float | None, str | None]:
    tender = rel.get("tender") or {}
    val = tender.get("value") or tender.get("minValue") or {}
    if isinstance(val, dict) and val.get("amount") is not None:
        try:
            return round(float(val["amount"]), 2), val.get("currency") or "GBP"
        except (ValueError, TypeError):
            pass
    for aw in rel.get("awards") or []:
        if not isinstance(aw, dict):
            continue
        aval = aw.get("value") or {}
        if isinstance(aval, dict) and aval.get("amount") is not None:
            try:
                return round(float(aval["amount"]), 2), aval.get("currency") or "GBP"
            except (ValueError, TypeError):
                pass
    return None, None


def _extract_cpv(tender: dict[str, Any]) -> tuple[str | None, str | None, list[str]]:
    codes: list[str] = []
    primary_code: str | None = None
    primary_desc: str | None = None

    cls = tender.get("classification")
    if isinstance(cls, dict) and cls.get("id"):
        primary_code = str(cls["id"]).strip()
        primary_desc = cls.get("description")
        codes.append(primary_code)

    for item in tender.get("items") or []:
        if not isinstance(item, dict):
            continue
        ic = item.get("classification")
        if isinstance(ic, dict) and ic.get("id"):
            cid = str(ic["id"]).strip()
            if cid not in codes:
                codes.append(cid)
            if not primary_code:
                primary_code = cid
                primary_desc = ic.get("description")
        for ac in item.get("additionalClassifications") or []:
            if isinstance(ac, dict) and ac.get("id"):
                cid = str(ac["id"]).strip()
                if cid not in codes:
                    codes.append(cid)

    return primary_code, primary_desc, codes


def _extract_notice_url(source: str, rel: dict[str, Any]) -> str:
    tender = rel.get("tender") or {}
    for doc in tender.get("documents") or []:
        if isinstance(doc, dict) and doc.get("url"):
            u = str(doc["url"]).strip()
            if "contractsfinder.service.gov.uk" in u or "find-tender.service.gov.uk" in u:
                return u
    ocid = str(rel.get("ocid") or "")
    rel_id = str(rel.get("id") or "")
    if source == "contracts_finder":
        notice_guid = ocid.replace("ocds-b5fd17-", "") if ocid.startswith("ocds-b5fd17-") else rel_id
        return f"https://www.contractsfinder.service.gov.uk/Notice/{notice_guid}"
    if rel_id:
        return f"https://www.find-tender.service.gov.uk/Notice/{rel_id}"
    return "https://www.find-tender.service.gov.uk/Search/Results"


def transform_release(source: str, rel: dict[str, Any], scraped_at: str) -> dict[str, Any]:
    tender = rel.get("tender") or {}
    buyer = rel.get("buyer") or {}
    tags = rel.get("tag") or []
    stage = _pick_stage(tags, tender.get("status"))
    val_amount, val_currency = _extract_value(rel)
    cpv_code, cpv_desc, all_cpvs = _extract_cpv(tender)

    tender_period = tender.get("tenderPeriod") or {}
    contract_period = tender.get("contractPeriod") or {}

    suppliers: list[str] = []
    for aw in rel.get("awards") or []:
        if not isinstance(aw, dict):
            continue
        for sup in aw.get("suppliers") or []:
            if isinstance(sup, dict) and sup.get("name"):
                name = str(sup["name"]).strip()
                if name and name not in suppliers:
                    suppliers.append(name)

    buyer_name = buyer.get("name")
    buyer_region = None
    for p in rel.get("parties") or []:
        if not isinstance(p, dict):
            continue
        roles = [str(r).lower() for r in (p.get("roles") or [])]
        if "buyer" in roles:
            if not buyer_name and p.get("name"):
                buyer_name = p["name"]
            addr = p.get("address") or {}
            if isinstance(addr, dict):
                parts = [addr.get("locality"), addr.get("region"), addr.get("postalCode")]
                buyer_region = ", ".join(str(x) for x in parts if x) or None
            break

    desc = tender.get("description")
    if isinstance(desc, str):
        desc = " ".join(desc.split())[:2000]

    return {
        "source": source,
        "ocid": rel.get("ocid"),
        "noticeId": rel.get("id"),
        "publishedDate": rel.get("date"),
        "stage": stage,
        "tags": tags,
        "tenderStatus": tender.get("status"),
        "title": tender.get("title") or "",
        "description": desc,
        "buyerName": buyer_name,
        "buyerRegion": buyer_region,
        "valueAmount": val_amount,
        "valueCurrency": val_currency,
        "cpvCode": cpv_code,
        "cpvDescription": cpv_desc,
        "allCpvCodes": all_cpvs,
        "procurementMethod": tender.get("procurementMethod"),
        "mainProcurementCategory": tender.get("mainProcurementCategory"),
        "submissionDeadline": tender_period.get("endDate"),
        "contractStartDate": contract_period.get("startDate"),
        "contractEndDate": contract_period.get("endDate"),
        "awardedSuppliers": suppliers,
        "noticeUrl": _extract_notice_url(source, rel),
        "scrapedAt": scraped_at,
    }


async def fetch_json(
    client: httpx.AsyncClient, url: str, params: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    for attempt in range(4):
        try:
            r = await client.get(url, params=params)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                await asyncio.sleep((1.5 ** attempt) + 0.5)
                continue
            Actor.log.warning(f"UK OCDS API returned HTTP {r.status_code} for {url}")
            return None
        except (httpx.TimeoutException, httpx.TransportError, ValueError) as exc:
            if attempt < 3:
                await asyncio.sleep((1.5 ** attempt) + 0.5)
                continue
            Actor.log.warning(f"UK OCDS error for {url}: {exc}")
            return None
    return None


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        raw_sources = inp.get("sources") or ["contracts_finder", "find_a_tender"]
        if isinstance(raw_sources, str):
            raw_sources = [s.strip() for s in raw_sources.split(",") if s.strip()]
        sources = [
            s.strip().lower()
            for s in raw_sources
            if s.strip().lower() in ("contracts_finder", "find_a_tender")
        ]
        if not sources:
            sources = ["contracts_finder", "find_a_tender"]

        days_back = max(1, min(365, int(inp.get("daysBack") or 14)))
        raw_stages = inp.get("stages") or []
        stage_set = {str(s).strip().lower() for s in raw_stages if str(s).strip()}
        keyword_lc = str(inp.get("keywordFilter") or "").strip().lower()
        cpv_prefix = str(inp.get("cpvPrefix") or "").strip()
        min_val = max(0, int(inp.get("minValueGbp") or 0))
        max_tenders = max(1, min(5000, int(inp.get("maxTenders") or 100)))

        since_dt = (
            datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_back)
        ).strftime("%Y-%m-%dT00:00:00Z")
        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()

        Actor.log.info(
            f"Querying UK OCDS portals={sources}, since={since_dt}, maxTenders={max_tenders}"
        )

        headers = {
            "User-Agent": "iOmzUKGovTendersMCP/1.0 (+https://apify.com/iomz)",
            "Accept": "application/json",
        }

        total_pushed = 0
        seen_keys: set[str] = set()
        limit_reached = False
        per_source_counts: dict[str, int] = {s: 0 for s in sources}
        # Split budget fairly across selected portals so both return items on default runs
        per_source_cap = max(1, (max_tenders + len(sources) - 1) // len(sources))

        async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True) as client:
            for src_idx, source in enumerate(sources):
                if total_pushed >= max_tenders or limit_reached:
                    break

                # Last source can absorb any unused budget from earlier source
                source_target = (
                    max_tenders - total_pushed
                    if src_idx == len(sources) - 1
                    else min(per_source_cap, max_tenders - total_pushed)
                )
                source_pushed = 0
                pages = 0
                max_pages = 25

                if source == "contracts_finder":
                    next_url: str | None = CF_OCDS_URL
                    params: dict[str, Any] | None = {
                        "publishedFrom": since_dt,
                        "size": 100,
                    }
                    if stage_set:
                        params["stages"] = ",".join(sorted(stage_set))
                else:
                    next_url = FTS_OCDS_URL
                    params = {
                        "updatedFrom": since_dt,
                        "limit": 100,
                    }
                    if stage_set:
                        params["stages"] = ",".join(sorted(stage_set))

                while next_url and source_pushed < source_target and pages < max_pages and not limit_reached:
                    if pages > 0:
                        await asyncio.sleep(0.35)
                    payload = await fetch_json(client, next_url, params=params)
                    params = None  # Subsequent cursor URLs carry query params
                    if not payload:
                        break

                    pages += 1
                    releases = payload.get("releases") or []
                    if not releases:
                        break

                    batch: list[dict[str, Any]] = []
                    for rel in releases:
                        if not isinstance(rel, dict):
                            continue
                        rec = transform_release(source, rel, scraped_at)
                        dedupe = f"{source}:{rec.get('noticeId') or rec.get('ocid')}"
                        if dedupe in seen_keys:
                            continue
                        seen_keys.add(dedupe)

                        if stage_set and rec["stage"].lower() not in stage_set:
                            continue
                        if keyword_lc:
                            blob = f"{rec.get('title') or ''} {rec.get('description') or ''} {rec.get('buyerName') or ''}".lower()
                            if keyword_lc not in blob:
                                continue
                        if cpv_prefix:
                            if not any(c.startswith(cpv_prefix) for c in (rec.get("allCpvCodes") or [])):
                                continue
                        if min_val > 0 and (rec.get("valueAmount") or 0) < min_val:
                            continue

                        batch.append(rec)
                        if source_pushed + len(batch) >= source_target:
                            break

                    if batch:
                        charge_res = await Actor.push_data(batch, charged_event_name=TENDER_EVENT_NAME)
                        source_pushed += len(batch)
                        per_source_counts[source] += len(batch)
                        total_pushed += len(batch)
                        Actor.log.info(
                            f"{source} page {pages}: pushed {len(batch)} notices "
                            f"(source={source_pushed}/{source_target}, total={total_pushed}/{max_tenders})"
                        )
                        if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                            Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                            limit_reached = True
                            break

                    next_url = (payload.get("links") or {}).get("next")

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "sources": sources,
                "since": since_dt,
                "perSourceCounts": per_source_counts,
                "totalTendersPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Pushed {total_pushed} UK OCDS tenders ({per_source_counts}).")
