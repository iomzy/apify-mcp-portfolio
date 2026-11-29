from __future__ import annotations

import asyncio
import datetime
import html as html_lib
import re
from typing import Any
from urllib.parse import parse_qs, urlencode, urljoin, urlparse, urlunparse

import httpx
from apify import Actor
from bs4 import BeautifulSoup

try:
    from impit import AsyncClient as ImpitAsyncClient
except ImportError:
    ImpitAsyncClient = None

AGENCY_EVENT_NAME = "agency-result"
CLUTCH_BASE = "https://clutch.co"
PCT_RE = re.compile(r"(\d+)\s*%\s*(.+)")
INT_RE = re.compile(r"(\d[\d,]*)")
FLOAT_RE = re.compile(r"(\d+(?:\.\d+)?)")


def normalize_category_url(raw: str) -> str | None:
    val = (raw or "").strip()
    if not val:
        return None
    if val.startswith("http://") or val.startswith("https://"):
        parsed = urlparse(val)
        if "clutch.co" not in parsed.netloc.lower():
            return None
        return val
    if val.lower().startswith("clutch.co/") or val.lower().startswith("www.clutch.co/"):
        return "https://" + val.lstrip("/")
    slug = val.strip("/")
    if not slug:
        return None
    return f"{CLUTCH_BASE}/{slug}"


def clean_website_url(href: str | None) -> str | None:
    if not href:
        return None
    href = href.strip()
    if not href:
        return None
    parsed = urlparse(href)
    target = href
    if "r.clutch.co" in parsed.netloc.lower():
        qs = parse_qs(parsed.query)
        u_vals = qs.get("u") or qs.get("url")
        if u_vals and u_vals[0]:
            target = u_vals[0].strip()
    try:
        t_parsed = urlparse(target)
        if t_parsed.scheme not in ("http", "https"):
            return target
        # Strip Clutch UTM tracking params while preserving any non-UTM params
        q_pairs = parse_qs(t_parsed.query, keep_blank_values=False)
        clean_q = {
            k: v for k, v in q_pairs.items() if not k.lower().startswith("utm_")
        }
        new_query = urlencode(clean_q, doseq=True)
        cleaned = urlunparse(
            (
                t_parsed.scheme,
                t_parsed.netloc,
                t_parsed.path,
                t_parsed.params,
                new_query,
                "",
            )
        )
        return cleaned.rstrip("/") if t_parsed.path in ("", "/") and not new_query else cleaned
    except Exception:
        return target


def _clean_text(node: Any) -> str | None:
    if node is None:
        return None
    txt = " ".join(node.get_text(" ", strip=True).split())
    return txt or None


def parse_service_focus(card: Any) -> list[dict[str, Any]]:
    services: list[dict[str, Any]] = []
    seen: set[str] = set()

    # Primary: full breakdown from chart tooltip items (includes collapsed services)
    for item in card.select(".provider__services-chart span.provider__services-chart-item"):
        tooltip = item.get("data-tooltip-content") or item.get("title") or ""
        tooltip_plain = BeautifulSoup(html_lib.unescape(str(tooltip)), "lxml").get_text(" ", strip=True)
        m = PCT_RE.search(tooltip_plain)
        if m:
            pct = int(m.group(1))
            svc = m.group(2).strip()
            key = svc.lower()
            if svc and key not in seen:
                seen.add(key)
                services.append({"service": svc, "sharePct": pct})

    # Fallback: visible text list
    if not services:
        for item in card.select(".provider__services-list .provider__services-list-item"):
            txt = _clean_text(item)
            if not txt:
                continue
            m = PCT_RE.search(txt)
            if m:
                pct = int(m.group(1))
                svc = m.group(2).strip()
                key = svc.lower()
                if svc and key not in seen:
                    seen.add(key)
                    services.append({"service": svc, "sharePct": pct})

    return services


def parse_directory_page(
    html_text: str, category_url: str, scraped_at: str
) -> tuple[list[dict[str, Any]], str | None]:
    soup = BeautifulSoup(html_text, "lxml")
    records: list[dict[str, Any]] = []

    cards = soup.select("li.provider-list-item")
    if not cards:
        cards = soup.select("div.provider.provider-row")

    for card in cards:
        row = card.select_one("div.provider.provider-row") if card.name == "li" else card
        if row is None:
            row = card

        clutch_id = str(row.get("data-clutch-pid") or "").strip() or None
        if not clutch_id and card.get("id", "").startswith("provider-"):
            clutch_id = card.get("id", "").replace("provider-", "").strip() or None

        title_link = row.select_one("h3.provider__title a.provider__title-link") or row.select_one(
            "a.provider__title-link"
        )
        company_name = (
            str(row.get("data-title") or "").strip()
            or _clean_text(title_link)
        )
        if not company_name:
            continue

        profile_href = title_link.get("href") if title_link else None
        if not profile_href:
            cta_profile = row.select_one('a.provider__cta-link[data-link_text="Profile Button"]')
            profile_href = cta_profile.get("href") if cta_profile else None
        profile_url = urljoin(CLUTCH_BASE, str(profile_href)) if profile_href else None

        web_link = row.select_one("a.website-link__item") or row.select_one(
            'a.provider__cta-link[data-link_text="Visit Website Button"]'
        )
        website_url = clean_website_url(web_link.get("href") if web_link else None)

        data_type = str(row.get("data-type") or "").strip()
        row_classes = " ".join(row.get("class") or []).lower()
        is_sponsored = data_type.lower() == "sponsor" or "sponsor" in row_classes

        pos_raw = str(row.get("data-position") or "").strip()
        list_position = int(pos_raw) if pos_raw.isdigit() else None

        rating_txt = _clean_text(row.select_one(".provider__rating .sg-rating__number"))
        rating_val: float | None = None
        if rating_txt:
            m = FLOAT_RE.search(rating_txt)
            if m:
                try:
                    rating_val = float(m.group(1))
                except ValueError:
                    rating_val = None

        reviews_txt = _clean_text(row.select_one(".provider__rating a.sg-rating__reviews"))
        review_count = 0
        if reviews_txt:
            m = INT_RE.search(reviews_txt)
            if m:
                try:
                    review_count = int(m.group(1).replace(",", ""))
                except ValueError:
                    review_count = 0

        verified_node = row.select_one(".provider__trust-signals .provider__verified-mark") or row.select_one(
            ".provider__verified-mark"
        )
        verification_tier = _clean_text(verified_node)

        min_project_size = _clean_text(row.select_one(".provider__highlights-item.min-project-size"))
        hourly_rate = _clean_text(row.select_one(".provider__highlights-item.hourly-rate"))
        employee_count = _clean_text(row.select_one(".provider__highlights-item.employees-count"))
        location = _clean_text(row.select_one(".provider__highlights-item.location"))

        service_focus = parse_service_focus(row)
        top_service = service_focus[0]["service"] if service_focus else None

        summary_node = row.select_one(".provider__description-text-more") or row.select_one(
            ".provider__description"
        )
        review_summary = _clean_text(summary_node)

        records.append(
            {
                "clutchId": clutch_id,
                "companyName": company_name,
                "profileUrl": profile_url,
                "websiteUrl": website_url,
                "isSponsored": is_sponsored,
                "listingType": data_type or ("Sponsor" if is_sponsored else "Directory"),
                "listPosition": list_position,
                "rating": rating_val,
                "reviewCount": review_count,
                "verificationTier": verification_tier,
                "minProjectSize": min_project_size,
                "hourlyRate": hourly_rate,
                "employeeCount": employee_count,
                "location": location,
                "topService": top_service,
                "serviceFocus": service_focus,
                "reviewSummary": review_summary,
                "categoryUrl": category_url,
                "scrapedAt": scraped_at,
            }
        )

    next_link = soup.select_one("a.sg-pagination-v2-next")
    next_url: str | None = None
    if next_link and next_link.get("href"):
        next_href = str(next_link.get("href")).strip()
        if next_href and not next_href.startswith("#") and "disabled" not in " ".join(next_link.get("class") or []).lower():
            next_url = urljoin(CLUTCH_BASE, next_href)

    return records, next_url


async def fetch_html(url: str, proxy_url: str | None) -> tuple[int | None, str]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Upgrade-Insecure-Requests": "1",
    }
    if ImpitAsyncClient is not None:
        try:
            kwargs: dict[str, Any] = {
                "browser": "chrome",
                "timeout": 30.0,
                "follow_redirects": True,
            }
            if proxy_url:
                kwargs["proxy"] = proxy_url
            async with ImpitAsyncClient(**kwargs) as client:
                r = await client.get(url, headers=headers)
                return r.status_code, r.text
        except Exception as exc:
            Actor.log.warning(f"impit request failed for {url}: {exc}; falling back to httpx")

    async with httpx.AsyncClient(
        headers=headers, timeout=30.0, follow_redirects=True, proxy=proxy_url
    ) as client:
        r = await client.get(url)
        return r.status_code, r.text


def passes_filters(
    rec: dict[str, Any],
    include_sponsored: bool,
    verified_only: bool,
    min_rating: float,
    min_reviews: int,
    location_filter: str,
) -> bool:
    if not include_sponsored and rec.get("isSponsored"):
        return False
    if verified_only and not rec.get("verificationTier"):
        return False
    if min_rating > 0:
        r = rec.get("rating")
        if r is None or r < min_rating:
            return False
    if min_reviews > 0:
        if (rec.get("reviewCount") or 0) < min_reviews:
            return False
    if location_filter:
        loc = (rec.get("location") or "").lower()
        if location_filter not in loc:
            return False
    return True


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        raw_urls = inp.get("categoryUrls") or []
        if isinstance(raw_urls, str):
            raw_urls = [u.strip() for u in raw_urls.split(",") if u.strip()]

        category_urls: list[str] = []
        seen_cats: set[str] = set()
        for raw in raw_urls:
            norm = normalize_category_url(str(raw))
            if norm and norm not in seen_cats:
                seen_cats.add(norm)
                category_urls.append(norm)

        if not category_urls:
            Actor.log.warning("No valid Clutch.co categoryUrls provided; exiting cleanly.")
            return

        max_per_cat = max(1, min(5000, int(inp.get("maxAgenciesPerCategory", 50))))
        include_sponsored = bool(inp.get("includeSponsored", True))
        verified_only = bool(inp.get("verifiedOnly", False))
        min_rating = float(inp.get("minRating") or 0)
        min_reviews = int(inp.get("minReviews") or 0)
        location_filter = str(inp.get("locationFilter") or "").strip().lower()

        proxy_cfg_obj = None
        proxy_cfg = inp.get("proxyConfiguration")
        if proxy_cfg is None:
            proxy_cfg = {"useApifyProxy": True}
        if isinstance(proxy_cfg, dict) and (
            proxy_cfg.get("useApifyProxy") or proxy_cfg.get("proxyUrls")
        ):
            proxy_cfg_obj = await Actor.create_proxy_configuration(
                actor_proxy_input=proxy_cfg
            )

        scraped_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        total_pushed = 0
        pages_fetched = 0
        blocked_pages = 0
        limit_reached = False

        for cat_url in category_urls:
            if limit_reached:
                break

            cat_pushed = 0
            seen_ids: set[str] = set()
            visited_urls: set[str] = set()
            current_url: str | None = cat_url
            page_num = 0
            max_pages = max(2, (max_per_cat // 25) + 5)

            Actor.log.info(f"Starting category: {cat_url} (max={max_per_cat})")

            while current_url and current_url not in visited_urls and cat_pushed < max_per_cat and page_num < max_pages:
                visited_urls.add(current_url)
                page_num += 1
                if pages_fetched > 0:
                    await asyncio.sleep(1.2)

                status = None
                html_text = ""
                for attempt in range(5):
                    proxy_url = await proxy_cfg_obj.new_url() if proxy_cfg_obj else None
                    try:
                        status, html_text = await fetch_html(current_url, proxy_url)
                        if status == 200 and ("provider-list-item" in html_text or "provider-row" in html_text):
                            break
                        if status == 404:
                            Actor.log.warning(f"Category page not found (HTTP 404): {current_url}")
                            break
                        Actor.log.warning(
                            f"HTTP {status} (len={len(html_text)}) on {current_url} (attempt {attempt + 1}/5)"
                        )
                    except Exception as exc:
                        Actor.log.warning(
                            f"Fetch error on {current_url} (attempt {attempt + 1}/5): {exc}"
                        )
                    await asyncio.sleep(min(4.0, 1.2 * (attempt + 1)))

                if status != 200 or ("provider-list-item" not in html_text and "provider-row" not in html_text):
                    blocked_pages += 1
                    Actor.log.warning(
                        f"Stopping category {cat_url} at page {page_num} (HTTP {status}). "
                        "If HTTP 403 occurred, enable Apify Proxy in proxyConfiguration."
                    )
                    break

                pages_fetched += 1
                parsed_recs, next_url = parse_directory_page(html_text, cat_url, scraped_at)
                Actor.log.info(
                    f"Page {page_num} ({current_url}): parsed {len(parsed_recs)} cards, next={bool(next_url)}"
                )
                if not parsed_recs:
                    break

                batch: list[dict[str, Any]] = []
                for rec in parsed_recs:
                    dedupe_key = rec.get("clutchId") or rec.get("profileUrl") or rec["companyName"]
                    if dedupe_key in seen_ids:
                        continue
                    seen_ids.add(dedupe_key)
                    if not passes_filters(
                        rec,
                        include_sponsored=include_sponsored,
                        verified_only=verified_only,
                        min_rating=min_rating,
                        min_reviews=min_reviews,
                        location_filter=location_filter,
                    ):
                        continue
                    batch.append(rec)
                    if cat_pushed + len(batch) >= max_per_cat:
                        break

                if batch:
                    charge_res = await Actor.push_data(batch, charged_event_name=AGENCY_EVENT_NAME)
                    cat_pushed += len(batch)
                    total_pushed += len(batch)
                    if charge_res and getattr(charge_res, "event_charge_limit_reached", False):
                        Actor.log.info("Max PPE charge limit reached; stopping cleanly.")
                        limit_reached = True
                        break

                current_url = next_url

            Actor.log.info(f"Finished category {cat_url}: pushed {cat_pushed} agencies.")

        await Actor.set_value(
            "RUN_SUMMARY",
            {
                "categoriesRequested": len(category_urls),
                "pagesFetched": pages_fetched,
                "blockedPages": blocked_pages,
                "totalAgenciesPushed": total_pushed,
                "scrapedAt": scraped_at,
            },
        )
        Actor.log.info(
            f"Done! Categories={len(category_urls)}, Pages={pages_fetched}, "
            f"Blocked={blocked_pages}, AgenciesPushed={total_pushed}."
        )
