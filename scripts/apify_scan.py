import argparse
import concurrent.futures
import datetime
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_PATH = DATA_DIR / "apify_api_sweep.json"
REF_DATE = datetime.datetime(2026, 11, 27, 23, 59, 59, tzinfo=datetime.timezone.utc)

LANE_KEYWORDS = {
    "A": [
        "noon", "extra saudi", "jarir", "carrefour", "talabat", "hungerstation",
        "jahez", "haraj", "dubizzle", "opensooq", "hatla2ee", "salla", "zid",
        "namshi", "jumia", "amazon sa", "amazon ae", "lulu hypermarket", "nahdi",
        "sharaf dg", "ounass", "syarah", "yallamotor", "mrsool", "keeta"
    ],
    "B": [
        "etimad", "bayut", "propertyfinder", "aqar", "aqarmap", "nawy",
        "wasalt", "bayt", "wuzzuf", "naukrigulf", "tanqeeb", "tender",
        "procurement", "yellowpages uae", "saudi real estate", "dubai real estate",
        "vezeeta"
    ],
    "C": [
        "g2", "capterra", "clutch", "trustradius", "producthunt", "wellfound",
        "ashby", "greenhouse", "lever", "workday", "sam.gov", "ted europa",
        "autotrader", "mobile.de", "idealista", "immoscout", "rightmove",
        "loopnet", "crexi", "thomasnet", "importyeti", "alibaba", "faire",
        "vinted", "stockx", "depop", "poshmark", "opentable", "doordash",
        "ubereats", "deliveroo", "justeat", "glassdoor", "reed", "seek",
        "stepstone", "trustpilot", "bbb"
    ],
}


def fetch_json(url: str, retries: int = 3) -> dict | None:
    headers = {"User-Agent": "apify-niche-hunter/1.0"}
    for attempt in range(retries):
        try:
            time.sleep(random.uniform(0.05, 0.2))
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1) + random.uniform(0.1, 0.5))
                continue
            print(f"[WARN] HTTP {e.code} for {url}", file=sys.stderr)
            return None
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(1.0 * (attempt + 1))
                continue
            print(f"[WARN] Error {e} for {url}", file=sys.stderr)
            return None
    return None


def parse_iso(dt_str: str | None) -> datetime.datetime | None:
    if not dt_str:
        return None
    try:
        return datetime.datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    except Exception:
        return None


def select_active_pricing(pricing_infos: list[dict] | None, current_pricing: dict | None) -> dict:
    chosen = None
    now = REF_DATE
    if pricing_infos:
        valid = []
        for p in pricing_infos:
            st = parse_iso(p.get("startedAt"))
            if st is None or st <= now:
                valid.append((st or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc), p))
        if valid:
            valid.sort(key=lambda x: x[0])
            chosen = valid[-1][1]
        else:
            chosen = pricing_infos[-1]
    if not chosen:
        chosen = current_pricing or {}

    model = chosen.get("pricingModel")
    min_charge = chosen.get("minimalMaxTotalChargeUsd")
    ppe = (chosen.get("pricingPerEvent") or {}).get("actorChargeEvents") or {}
    has_actor_start = "apify-actor-start" in ppe
    primary_price = None
    if ppe:
        # Prefer primary event, else first non-actor-start event
        primary_ev = None
        for k, ev in ppe.items():
            if k == "apify-actor-start":
                continue
            if ev.get("isPrimaryEvent"):
                primary_ev = ev
                break
            if primary_ev is None:
                primary_ev = ev
        if primary_ev:
            if primary_ev.get("eventPriceUsd") is not None:
                primary_price = primary_ev.get("eventPriceUsd")
            else:
                tiered = primary_ev.get("eventTieredPricingUsd") or {}
                free_tier = tiered.get("FREE") or next(iter(tiered.values()), {})
                primary_price = free_tier.get("tieredEventPriceUsd")

    est_per_1000 = None
    if model == "PAY_PER_EVENT" and primary_price is not None:
        est_per_1000 = round(primary_price * 1000, 4)
    elif model == "PRICE_PER_DATASET_ITEM" and chosen.get("pricePerUnitUsd") is not None:
        est_per_1000 = round(chosen.get("pricePerUnitUsd") * 1000, 4)

    return {
        "pricingModel": model,
        "primaryEventPriceUsd": primary_price,
        "estimatedPricePer1000Usd": est_per_1000,
        "minimalMaxTotalChargeUsd": min_charge,
        "hasActorStartEvent": has_actor_start,
        "pricePerUnitUsd": chosen.get("pricePerUnitUsd"),
        "actorChargeEvents": ppe if ppe else None,
    }


def search_store(keyword: str, lane: str) -> tuple[str, str, list[dict]]:
    q = urllib.parse.quote(keyword)
    url = f"https://api.apify.com/v2/store?search={q}&limit=30"
    data = fetch_json(url)
    items = (data or {}).get("data", {}).get("items", []) or []
    return keyword, lane, items


def enrich_actor(actor_rec: dict) -> dict:
    username = actor_rec["username"]
    name = actor_rec["name"]
    url = f"https://api.apify.com/v2/acts/{urllib.parse.quote(username)}~{urllib.parse.quote(name)}"
    res = fetch_json(url)
    if not res or not res.get("data"):
        actor_rec["detailEnriched"] = False
        return actor_rec
    d = res["data"]
    stats = d.get("stats") or actor_rec.get("stats") or {}
    run_stats_30d = stats.get("publicActorRunStats30Days") or {}
    total_30d = run_stats_30d.get("TOTAL")
    succeeded_30d = run_stats_30d.get("SUCCEEDED")
    success_rate = None
    if isinstance(total_30d, (int, float)) and total_30d > 0 and isinstance(succeeded_30d, (int, float)):
        success_rate = round((succeeded_30d / total_30d) * 100, 2)

    mod_dt = parse_iso(d.get("modifiedAt"))
    days_since_mod = (REF_DATE - mod_dt).days if mod_dt else None

    actor_rec.update({
        "detailEnriched": True,
        "createdAt": d.get("createdAt"),
        "modifiedAt": d.get("modifiedAt"),
        "daysSinceModified": days_since_mod,
        "isDeprecated": d.get("isDeprecated"),
        "defaultRunOptions": d.get("defaultRunOptions"),
        "stats": stats,
        "runCount30d": total_30d,
        "successRate30d": success_rate,
        "pricingInfo": select_active_pricing(d.get("pricingInfos"), actor_rec.get("currentPricingInfo")),
    })
    return actor_rec


def build_base_record(item: dict) -> dict:
    username = item.get("username", "")
    name = item.get("name", "")
    stats = item.get("stats") or {}
    return {
        "id": item.get("id"),
        "username": username,
        "name": name,
        "slug": f"{username}/{name}",
        "storeUrl": f"https://apify.com/{username}/{name}",
        "title": item.get("title"),
        "description": item.get("description"),
        "categories": item.get("categories") or [],
        "notice": item.get("notice"),
        "isVerified": item.get("isVerified"),
        "stats": stats,
        "currentPricingInfo": item.get("currentPricingInfo"),
        "pricingInfo": select_active_pricing(None, item.get("currentPricingInfo")),
        "matchedKeywords": [],
        "lanes": [],
        "detailEnriched": False,
        "modifiedAt": None,
        "daysSinceModified": None,
        "runCount30d": None,
        "successRate30d": None,
    }


def main():
    parser = argparse.ArgumentParser(description="Sweep Apify Store API across Lanes A-D.")
    parser.add_argument("--extra-keywords", type=str, default="", help="Comma-separated extra keywords (Lane D) to merge into sweep.")
    parser.add_argument("--max-detail", type=int, default=220, help="Max detail API calls.")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    existing_actors: dict[str, dict] = {}
    keyword_summary: dict[str, dict] = {}

    if args.extra_keywords and OUTPUT_PATH.exists():
        with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
            prev = json.load(f)
        for a in prev.get("actors", []):
            existing_actors[a["id"]] = a
        keyword_summary = prev.get("keywordSummary", {})
        kw_pairs = [(kw.strip(), "D") for kw in args.extra_keywords.split(",") if kw.strip()]
    else:
        kw_pairs = [(kw, lane) for lane, kws in LANE_KEYWORDS.items() for kw in kws]

    print(f"Searching {len(kw_pairs)} keywords on Apify Store API...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(search_store, kw, lane) for kw, lane in kw_pairs]
        for fut in concurrent.futures.as_completed(futures):
            kw, lane, items = fut.result()
            keyword_summary[kw] = {
                "lane": lane,
                "resultCount": len(items),
                "topSlugs": [f"{it.get('username')}/{it.get('name')}" for it in items[:5]],
                "topUsers": [((it.get("stats") or {}).get("totalUsers") or 0) for it in items[:5]],
            }
            for it in items:
                aid = it.get("id")
                if not aid:
                    continue
                if aid not in existing_actors:
                    existing_actors[aid] = build_base_record(it)
                rec = existing_actors[aid]
                if kw not in rec["matchedKeywords"]:
                    rec["matchedKeywords"].append(kw)
                if lane not in rec["lanes"]:
                    rec["lanes"].append(lane)

    # Select candidates to enrich via /v2/acts/<user>~<slug>
    to_enrich: list[dict] = []
    if args.extra_keywords:
        extra_set = {kw.strip() for kw in args.extra_keywords.split(",") if kw.strip()}
        for rec in existing_actors.values():
            if not rec.get("detailEnriched") and any(k in extra_set for k in rec["matchedKeywords"]):
                to_enrich.append(rec)
    else:
        ab_candidates = [
            r for r in existing_actors.values()
            if any(l in ("A", "B") for l in r["lanes"]) and not r.get("detailEnriched")
        ]
        ab_candidates.sort(key=lambda r: (r.get("stats") or {}).get("totalUsers") or 0, reverse=True)

        c_candidates = []
        for r in existing_actors.values():
            if r.get("detailEnriched") or any(l in ("A", "B") for l in r["lanes"]):
                continue
            st = r.get("stats") or {}
            users = st.get("totalUsers") or 0
            rating = st.get("actorReviewRating")
            notice = r.get("notice")
            if (150 <= users <= 8000) or (rating is not None and rating < 4.3) or (notice and notice != "NONE"):
                c_candidates.append(r)
        c_candidates.sort(key=lambda r: (r.get("stats") or {}).get("totalUsers") or 0, reverse=True)

        seen_ids = set()
        for r in ab_candidates[:90] + c_candidates:
            if r["id"] not in seen_ids:
                seen_ids.add(r["id"])
                to_enrich.append(r)
            if len(to_enrich) >= args.max_detail:
                break

    print(f"Enriching {len(to_enrich)} actors via /v2/acts/...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        enriched = list(ex.map(enrich_actor, to_enrich))
    for rec in enriched:
        existing_actors[rec["id"]] = rec

    actors_list = sorted(
        existing_actors.values(),
        key=lambda r: (r.get("stats") or {}).get("totalUsers") or 0,
        reverse=True,
    )

    payload = {
        "meta": {
            "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "referenceDate": REF_DATE.isoformat(),
            "totalKeywordsQueried": len(keyword_summary),
            "uniqueActorsFound": len(actors_list),
            "detailEnrichedCount": sum(1 for a in actors_list if a.get("detailEnriched")),
        },
        "keywordSummary": keyword_summary,
        "actors": actors_list,
    }
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    # Print summary
    zero_or_thin_ab = [
        (kw, info["lane"], info["resultCount"], max(info["topUsers"], default=0))
        for kw, info in keyword_summary.items()
        if info["lane"] in ("A", "B") and (info["resultCount"] <= 2 or max(info["topUsers"], default=0) < 100)
    ]
    print(f"\nSaved {len(actors_list)} actors to {OUTPUT_PATH}")
    print(f"Lane A/B zero or thin supply keywords ({len(zero_or_thin_ab)}):")
    for kw, lane, cnt, max_u in zero_or_thin_ab:
        print(f"  [{lane}] {kw}: results={cnt}, maxUsers={max_u}")

    weak_c = []
    for a in actors_list:
        u = (a.get("stats") or {}).get("totalUsers") or 0
        sr = a.get("successRate30d")
        dsm = a.get("daysSinceModified")
        rat = (a.get("stats") or {}).get("actorReviewRating")
        if 200 <= u <= 5000 and ((sr is not None and sr < 90) or (dsm is not None and dsm > 90) or (rat is not None and rat < 4.0)):
            weak_c.append((a["slug"], u, sr, dsm, rat, a["lanes"]))
    print(f"\nWeak/Stale Sweet-Spot Actors (200-5000 users): {len(weak_c)}")
    for slug, u, sr, dsm, rat, lanes in weak_c[:25]:
        print(f"  {slug} | users={u} | sr30d={sr}% | daysMod={dsm} | rating={rat} | lanes={lanes}")


if __name__ == "__main__":
    main()
