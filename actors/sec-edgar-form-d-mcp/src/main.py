from __future__ import annotations

import asyncio
import datetime
import xml.etree.ElementTree as ET
from typing import Any

import httpx
from apify import Actor

SEC_EFTS_URL = "https://efts.sec.gov/LATEST/search-index"
FILING_EVENT_NAME = "filing-result"
SEC_HEADERS = {
    "User-Agent": "iOmzSecFormDScraper/1.0 (https://apify.com/iomz; contact@apify.com)",
    "Accept": "application/json, application/xml, text/xml, */*",
}


def _txt(root: ET.Element, path: str) -> str | None:
    el = root.find(path)
    if el is not None and el.text:
        val = el.text.strip()
        return val if val else None
    return None


def _bool_txt(root: ET.Element, path: str) -> bool:
    val = (_txt(root, path) or "").lower()
    return val in ("true", "1", "yes")


def _int_txt(root: ET.Element, path: str) -> int | None:
    val = _txt(root, path)
    if not val or val.lower() in ("indefinite", "none", "n/a"):
        return None
    try:
        return int(float(val.replace(",", "")))
    except ValueError:
        return None


def parse_form_d_xml(
    xml_text: str,
    cik_str: str,
    adsh: str,
    filing_date: str | None,
    form_type: str | None,
    scraped_at: str,
) -> dict[str, Any] | None:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None

    entity_name = _txt(root, ".//primaryIssuer/entityName")
    if not entity_name:
        return None

    industry_group = _txt(root, ".//industryGroup/industryGroupType")
    pooled_type = _txt(root, ".//industryGroup/investmentFundInfo/investmentFundType")
    is_pooled = bool(
        pooled_type
        or (industry_group and "pooled investment fund" in industry_group.lower())
        or _bool_txt(root, ".//typesOfSecuritiesOffered/isPooledInvestmentFundType")
    )

    total_offering = _int_txt(root, ".//offeringSalesAmounts/totalOfferingAmount")
    total_sold = _int_txt(root, ".//offeringSalesAmounts/totalAmountSold")
    total_remaining = _int_txt(root, ".//offeringSalesAmounts/totalRemaining")
    min_investment = _int_txt(root, ".//minimumInvestmentAccepted")
    investors_count = _int_txt(root, ".//investors/totalNumberAlreadyInvested")

    city = _txt(root, ".//primaryIssuer/issuerAddress/city")
    state = _txt(root, ".//primaryIssuer/issuerAddress/stateOrCountry")
    zip_code = _txt(root, ".//primaryIssuer/issuerAddress/zipCode")
    jurisdiction = _txt(root, ".//primaryIssuer/jurisdictionOfInc")
    entity_type = _txt(root, ".//primaryIssuer/entityType")
    year_of_inc = _txt(root, ".//primaryIssuer/yearOfInc/value")
    revenue_range = _txt(root, ".//issuerSize/revenueRange")
    first_sale_date = _txt(root, ".//typeOfFiling/dateOfFirstSale/value")
    is_amendment = _bool_txt(root, ".//typeOfFiling/newOrAmendment/isAmendment")

    exemptions = [
        el.text.strip()
        for el in root.findall(".//federalExemptionsExclusions/item")
        if el.text and el.text.strip()
    ]

    security_types: list[str] = []
    for tag, label in [
        ("isEquityType", "Equity"),
        ("isDebtType", "Debt"),
        ("isOptionToAcquireType", "Option/Warrant"),
        ("isSecurityToBeAcquiredType", "Convertible/SAFE"),
        ("isPooledInvestmentFundType", "Pooled Investment Fund"),
        ("isTenantInCommonType", "Tenant in Common"),
        ("isMineralPropertyType", "Mineral Property"),
        ("isOtherType", "Other"),
    ]:
        if _bool_txt(root, f".//typesOfSecuritiesOffered/{tag}"):
            security_types.append(label)

    # Extract commercial executive/director names & roles from public SEC Form D
    executives: list[dict[str, Any]] = []
    for person in root.findall(".//relatedPersonsList/relatedPersonInfo")[:10]:
        first = _txt(person, ".//relatedPersonName/firstName") or ""
        last = _txt(person, ".//relatedPersonName/lastName") or ""
        full_name = f"{first} {last}".strip()
        rels = [
            r.text.strip()
            for r in person.findall(".//relatedPersonRelationshipList/relationship")
            if r.text and r.text.strip()
        ]
        if full_name:
            executives.append({"name": full_name, "relationships": rels})

    lead_exec = None
    if executives:
        lead = executives[0]
        role_str = ", ".join(lead["relationships"])
        lead_exec = f"{lead['name']} ({role_str})" if role_str else lead["name"]

    cik_int = str(int(cik_str)) if cik_str.isdigit() else cik_str
    adsh_nodash = adsh.replace("-", "")
    filing_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{adsh_nodash}/{adsh}-index.htm"
    xml_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{adsh_nodash}/primary_doc.xml"

    return {
        "cik": cik_str.zfill(10) if cik_str.isdigit() else cik_str,
        "accessionNumber": adsh,
        "formType": form_type or ("D/A" if is_amendment else "D"),
        "isAmendment": is_amendment,
        "filingDate": filing_date,
        "dateOfFirstSale": first_sale_date,
        "entityName": entity_name,
        "entityType": entity_type,
        "jurisdictionOfInc": jurisdiction,
        "yearOfInc": year_of_inc,
        "industryGroup": industry_group,
        "isPooledInvestmentFund": is_pooled,
        "pooledFundType": pooled_type,
        "revenueRange": revenue_range,
        "totalOfferingUsd": total_offering,
        "totalSoldUsd": total_sold,
        "totalRemainingUsd": total_remaining,
        "minimumInvestmentUsd": min_investment,
        "investorsCount": investors_count,
        "securityTypes": security_types,
        "federalExemptions": exemptions,
        "city": city,
        "state": state,
        "zipCode": zip_code,
        "leadExecutive": lead_exec,
        "executives": executives,
        "filingUrl": filing_url,
        "xmlUrl": xml_url,
        "scrapedAt": scraped_at,
    }


async def fetch_with_retry(
    client: httpx.AsyncClient, url: str, params: dict[str, Any] | None = None
) -> httpx.Response | None:
    for attempt in range(4):
        try:
            r = await client.get(url, params=params)
            if r.status_code == 200:
                return r
            if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                await asyncio.sleep((1.5 ** attempt) + 0.6)
                continue
            Actor.log.warning(f"SEC EDGAR returned HTTP {r.status_code} for {url}")
            return None
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            if attempt < 3:
                await asyncio.sleep((1.5 ** attempt) + 0.6)
                continue
            Actor.log.warning(f"SEC EDGAR network error for {url}: {exc}")
            return None
    return None


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        days_back = max(1, min(365, int(inp.get("daysBack") or 14)))
        new_only = bool(inp.get("newFilingsOnly", False))
        exclude_pooled = bool(inp.get("excludePooledFunds", True))
        industry_lc = str(inp.get("industryFilter") or "").strip().lower()
        state_uc = str(inp.get("stateFilter") or "").strip().upper()
        min_offering = max(0, int(inp.get("minOfferingUsd") or 0))
        min_sold = max(0, int(inp.get("minSoldUsd") or 0))
        max_filings = max(1, min(2000, int(inp.get("maxFilings") or 50)))

        today = datetime.datetime.now(datetime.timezone.utc).date()
        start_dt = (today - datetime.timedelta(days=days_back)).isoformat()
        end_dt = today.isoformat()
        forms_param = "D" if new_only else "D,D/A"

        Actor.log.info(
            f"Querying SEC EDGAR Form D: forms={forms_param}, range={start_dt}..{end_dt}, "
            f"excludePooledFunds={exclude_pooled}, maxFilings={max_filings}"
        )

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        total_scanned = 0
        total_available: int | None = None
        offset = 0
        page_size = 100
        seen_adsh: set[str] = set()
        limit_reached = False
        # Respect SEC fair-access rate limit (<10 req/sec -> max 4 concurrent + small pause)
        sem = asyncio.Semaphore(4)

        async with httpx.AsyncClient(headers=SEC_HEADERS, timeout=25.0, follow_redirects=True) as client:
            while total_pushed < max_filings and not limit_reached and offset < 5000:
                params = {
                    "forms": forms_param,
                    "dateRange": "custom",
                    "startdt": start_dt,
                    "enddt": end_dt,
                    "from": offset,
                    "size": page_size,
                }
                resp = await fetch_with_retry(client, SEC_EFTS_URL, params=params)
                if resp is None:
                    break

                data = resp.json()
                hits_obj = data.get("hits") or {}
                if total_available is None:
                    tot = hits_obj.get("total")
                    total_available = tot.get("value") if isinstance(tot, dict) else tot
                hits = hits_obj.get("hits") or []
                if not hits:
                    break

                candidates: list[tuple[str, str, str | None, str | None]] = []
                for h in hits:
                    src = h.get("_source") or {}
                    adsh = str(src.get("adsh") or "").strip()
                    ciks = src.get("ciks") or []
                    cik = str(ciks[0]).strip() if ciks else ""
                    if not adsh or not cik or adsh in seen_adsh:
                        continue
                    seen_adsh.add(adsh)
                    if state_uc:
                        biz_states = [str(s).upper() for s in (src.get("biz_states") or [])]
                        if biz_states and state_uc not in biz_states:
                            continue
                    candidates.append((cik, adsh, src.get("file_date"), src.get("form")))

                async def enrich_one(item: tuple[str, str, str | None, str | None]) -> dict[str, Any] | None:
                    cik_s, adsh_s, fdate, ftype = item
                    cik_i = str(int(cik_s)) if cik_s.isdigit() else cik_s
                    xml_url = f"https://www.sec.gov/Archives/edgar/data/{cik_i}/{adsh_s.replace('-', '')}/primary_doc.xml"
                    async with sem:
                        await asyncio.sleep(0.15)
                        r_xml = await fetch_with_retry(client, xml_url)
                        if r_xml is None:
                            return None
                        return parse_form_d_xml(r_xml.text, cik_s, adsh_s, fdate, ftype, scraped_at)

                # Process in small chunks of 16 to avoid over-fetching XMLs past max_filings
                for i in range(0, len(candidates), 16):
                    if total_pushed >= max_filings or limit_reached:
                        break
                    chunk = candidates[i : i + 16]
                    total_scanned += len(chunk)
                    results = await asyncio.gather(*(enrich_one(c) for c in chunk))
                    batch: list[dict[str, Any]] = []
                    for rec in results:
                        if not rec:
                            continue
                        if exclude_pooled and rec["isPooledInvestmentFund"]:
                            continue
                        if industry_lc and industry_lc not in (rec.get("industryGroup") or "").lower():
                            continue
                        if state_uc and (rec.get("state") or "").upper() != state_uc:
                            continue
                        if min_offering > 0 and (rec.get("totalOfferingUsd") or 0) < min_offering:
                            continue
                        if min_sold > 0 and (rec.get("totalSoldUsd") or 0) < min_sold:
                            continue
                        batch.append(rec)
                        if total_pushed + len(batch) >= max_filings:
                            break

                    if batch:
                        charge_res = await Actor.push_data(batch, charged_event_name=FILING_EVENT_NAME)
                        total_pushed += len(batch)
                        Actor.log.info(
                            f"Pushed {len(batch)} Form D filings (total={total_pushed}/{max_filings}, scanned={total_scanned})"
                        )
                        if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                            Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                            limit_reached = True
                            break

                offset += len(hits)
                if len(hits) < page_size:
                    break

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "dateRange": f"{start_dt}..{end_dt}",
                "totalAvailableInIndex": total_available,
                "xmlFilingsScanned": total_scanned,
                "totalFilingsPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(f"Done! Scanned {total_scanned} XMLs, pushed {total_pushed} SEC Form D filings.")
