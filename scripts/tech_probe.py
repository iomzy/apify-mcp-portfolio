import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "tech_inspection.json"

TARGETS = [
    {
        "rank": 1,
        "id": "greenhouse_ats",
        "name": "Greenhouse ATS Job Boards",
        "urls": [
            "https://boards-api.greenhouse.io/v1/boards/stripe/jobs?content=true",
            "https://boards-api.greenhouse.io/v1/boards/anthropic/jobs",
            "https://job-boards.greenhouse.io/stripe",
        ],
    },
    {
        "rank": 2,
        "id": "g2_saas",
        "name": "G2 Software Products & Reviews",
        "urls": [
            "https://www.g2.com/products/hubspot-crm/reviews",
            "https://www.g2.com/categories/crm",
        ],
    },
    {
        "rank": 3,
        "id": "clutch_b2b",
        "name": "Clutch.co B2B Agencies & Reviews",
        "urls": [
            "https://clutch.co/agencies/digital-marketing",
            "https://clutch.co/web-developers",
        ],
    },
    {
        "rank": 4,
        "id": "ted_europa_tenders",
        "name": "TED Europa EU Public Procurement Tenders",
        "urls": [
            "https://api.ted.europa.eu/v3/notices/search",
            "https://ted.europa.eu/en/search/result",
        ],
        "post_json": {
            "url": "https://api.ted.europa.eu/v3/notices/search",
            "body": {"query": "classification-cpv = 72000000", "fields": ["ND", "PD", "TI"], "limit": 3, "page": 1},
        },
    },
    {
        "rank": 5,
        "id": "sam_gov_tenders",
        "name": "SAM.gov Federal Procurement Contracts",
        "urls": [
            "https://sam.gov/api/prod/sgs/v1/search/?index=opp&page=0&size=3&mode=search&is_active=true",
            "https://sam.gov/search/?index=opp",
        ],
    },
    {
        "rank": 6,
        "id": "propertyfinder_mena",
        "name": "PropertyFinder (UAE / KSA)",
        "urls": [
            "https://www.propertyfinder.ae/en/buy/properties-for-sale.html",
            "https://www.propertyfinder.sa/en/buy/properties-for-sale.html",
        ],
    },
    {
        "rank": 7,
        "id": "dutch_supermarkets",
        "name": "Dutch Supermarkets (Albert Heijn / Jumbo)",
        "urls": [
            "https://www.ah.nl/producten",
            "https://api.ah.nl/mobile-services/product/search/v2?query=melk&size=3",
            "https://www.jumbo.com/producten/",
        ],
    },
    {
        "rank": 8,
        "id": "capterra_saas",
        "name": "Capterra B2B Software & Reviews",
        "urls": [
            "https://www.capterra.com/p/152398/HubSpot-CRM/",
            "https://www.capterra.com/customer-relationship-management-software/",
        ],
    },
    {
        "rank": 9,
        "id": "etimad_ksa",
        "name": "Etimad Saudi Government Tenders",
        "urls": [
            "https://tenders.etimad.sa/Tender/AllTendersForVisitor",
            "https://tenders.etimad.sa/Tender/AllTendersForVisitorAsync?PageSize=6&PageNumber=1",
        ],
    },
    {
        "rank": 10,
        "id": "producthunt_launches",
        "name": "ProductHunt Launches & Makers",
        "urls": [
            "https://www.producthunt.com/",
            "https://www.producthunt.com/leaderboard/daily/2026/11/26",
        ],
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def probe_url(url: str, post_body: dict | None = None) -> dict:
    hdrs = dict(HEADERS)
    data = None
    method = "GET"
    if post_body is not None:
        method = "POST"
        data = json.dumps(post_body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
        hdrs["Accept"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    status = None
    final_url = url
    resp_headers = {}
    body_text = ""
    err = None
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status = resp.status
            final_url = resp.geturl()
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            body_text = resp.read(250000).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        status = e.code
        final_url = e.geturl() or url
        resp_headers = {k.lower(): v for k, v in (e.headers or {}).items()}
        try:
            body_text = e.read(65536).decode("utf-8", errors="replace")
        except Exception:
            body_text = ""
        err = f"HTTPError {e.code}"
    except Exception as e:
        err = str(e)

    antibot = []
    server = resp_headers.get("server", "")
    if "cf-ray" in resp_headers or "cloudflare" in server.lower():
        antibot.append("cloudflare")
    if resp_headers.get("cf-mitigated"):
        antibot.append(f"cf-mitigated:{resp_headers.get('cf-mitigated')}")
    if any("datadome" in k or "datadome" in v.lower() for k, v in resp_headers.items()):
        antibot.append("datadome")
    if any("akamai" in k or "akamai" in v.lower() for k, v in resp_headers.items()):
        antibot.append("akamai")
    set_cookie = resp_headers.get("set-cookie", "")
    for marker in ("_abck", "datadome", "__cf_bm", "cf_clearance", "aws-waf-token", "px"):
        if marker in set_cookie.lower() or marker in body_text.lower():
            antibot.append(f"marker:{marker}")
    if "just a moment" in body_text.lower() or "cf-turnstile" in body_text.lower() or "verify you are human" in body_text.lower():
        antibot.append("challenge_page")

    ssr_signals = []
    for sig in ("__NEXT_DATA__", "__NUXT__", "application/ld+json", "__INITIAL_STATE__", "apollo", "graphql"):
        if sig.lower() in body_text.lower():
            ssr_signals.append(sig)

    json_keys = None
    if body_text.strip().startswith("{") or body_text.strip().startswith("["):
        try:
            parsed = json.loads(body_text)
            if isinstance(parsed, dict):
                json_keys = list(parsed.keys())[:15]
            elif isinstance(parsed, list):
                json_keys = [f"list_len_{len(parsed)}"]
        except Exception:
            pass

    return {
        "method": method,
        "url": url,
        "finalUrl": final_url,
        "status": status,
        "error": err,
        "contentType": resp_headers.get("content-type"),
        "server": server,
        "antibotSignals": sorted(set(antibot)),
        "ssrSignals": ssr_signals,
        "jsonKeys": json_keys,
        "bytesSampled": len(body_text),
    }


def main():
    results = []
    for t in TARGETS:
        print(f"Probing #{t['rank']} {t['name']}...")
        probes = []
        for u in t["urls"]:
            if t.get("post_json") and u == t["post_json"]["url"]:
                probes.append(probe_url(u, t["post_json"]["body"]))
            else:
                probes.append(probe_url(u))
        results.append({
            "rank": t["rank"],
            "id": t["id"],
            "name": t["name"],
            "probes": probes,
        })
        for p in probes:
            print(f"  {p['method']} {p['status']} {p['url']} | antibot={p['antibotSignals']} | ssr={p['ssrSignals']} | json={p['jsonKeys']}")

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump({"targets": results}, f, indent=2, ensure_ascii=False)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
