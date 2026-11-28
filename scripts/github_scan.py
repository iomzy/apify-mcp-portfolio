import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
APIFY_SWEEP_PATH = DATA_DIR / "apify_api_sweep.json"
OUTPUT_PATH = DATA_DIR / "github_stale.json"

QUERIES = [
    ("global_scraper", "scraper stars:40..1000 pushed:<2026-02-27 archived:false"),
    ("unofficial_api", '"unofficial api" stars:40..1000 pushed:<2026-02-27 archived:false'),
    ("ecommerce_price", "ecommerce OR price scraper stars:40..1000 pushed:<2026-02-27 archived:false"),
    ("real_estate", '"real estate" OR property scraper stars:40..1000 pushed:<2026-02-27 archived:false'),
    ("jobs_tender", "jobs OR tender OR procurement scraper stars:40..1000 pushed:<2026-02-27 archived:false"),
    ("delivery_menu", "menu OR delivery OR restaurant scraper stars:40..1000 pushed:<2026-02-27 archived:false"),
    ("mena_platforms", "noon OR talabat OR haraj OR bayut OR dubizzle OR propertyfinder OR salla OR carrefour OR jarir OR etimad"),
    ("b2b_directory", "b2b OR directory OR reviews OR saas scraper stars:40..1000 pushed:<2026-02-27 archived:false"),
]

MENA_TERMS = ["noon", "talabat", "haraj", "bayut", "dubizzle", "propertyfinder", "salla", "carrefour", "jarir", "etimad", "hungerstation", "jahez", "wuzzuf", "aqar"]


def gh_fetch(url: str) -> dict | list | None:
    headers = {
        "User-Agent": "apify-niche-hunter/1.0",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                retry_after = e.headers.get("Retry-After")
                wait_s = int(retry_after) if retry_after and retry_after.isdigit() else 15 * (attempt + 1)
                print(f"[WARN] GitHub HTTP {e.code} on {url}; waiting {wait_s}s", file=sys.stderr)
                time.sleep(wait_s)
                continue
            print(f"[WARN] GitHub HTTP {e.code} on {url}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"[WARN] GitHub error {e} on {url}", file=sys.stderr)
            time.sleep(2)
    return None


def apify_store_quick_check(term: str) -> dict:
    q = urllib.parse.quote(term)
    url = f"https://api.apify.com/v2/store?search={q}&limit=5"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "apify-niche-hunter/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        items = (d.get("data") or {}).get("items") or []
        return {
            "query": term,
            "count": len(items),
            "top": [
                {
                    "slug": f"{it.get('username')}/{it.get('name')}",
                    "totalUsers": (it.get("stats") or {}).get("totalUsers"),
                    "url": f"https://apify.com/{it.get('username')}/{it.get('name')}",
                }
                for it in items[:3]
            ],
        }
    except Exception:
        return {"query": term, "count": None, "top": []}


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    repos_by_name: dict[str, dict] = {}

    for idx, (label, q) in enumerate(QUERIES):
        if idx > 0:
            time.sleep(6.5)
        encoded = urllib.parse.quote(q)
        url = f"https://api.github.com/search/repositories?q={encoded}&sort=stars&order=desc&per_page=25"
        print(f"[{idx+1}/{len(QUERIES)}] GitHub search: {label}")
        data = gh_fetch(url)
        items = (data or {}).get("items") or []
        for r in items:
            full_name = r.get("full_name")
            if not full_name:
                continue
            stars = r.get("stargazers_count") or 0
            pushed_at = r.get("pushed_at") or ""
            open_issues = r.get("open_issues_count") or 0
            is_mena = label == "mena_platforms" or any(
                t in (full_name + " " + (r.get("description") or "")).lower() for t in MENA_TERMS
            )
            is_stale_target = (40 <= stars <= 1000) and (pushed_at < "2026-02-27") and (open_issues >= 5)
            if not (is_stale_target or (is_mena and stars >= 10)):
                continue

            if full_name not in repos_by_name:
                repos_by_name[full_name] = {
                    "fullName": full_name,
                    "htmlUrl": r.get("html_url"),
                    "description": r.get("description"),
                    "stars": stars,
                    "forks": r.get("forks_count"),
                    "openIssuesCount": open_issues,
                    "pushedAt": pushed_at,
                    "language": r.get("language"),
                    "topics": r.get("topics") or [],
                    "matchedQueries": [],
                    "isMenaMatch": is_mena,
                    "recentOpenIssues": [],
                    "apifySupplyCheck": None,
                }
            if label not in repos_by_name[full_name]["matchedQueries"]:
                repos_by_name[full_name]["matchedQueries"].append(label)

    # Sort by commercial relevance & stars, fetch issues for top 15
    candidates = sorted(
        repos_by_name.values(),
        key=lambda x: (x["isMenaMatch"], x["openIssuesCount"] >= 5, x["stars"]),
        reverse=True,
    )

    top_for_issues = candidates[:15]
    print(f"Fetching open issues for top {len(top_for_issues)} repos...")
    for repo in top_for_issues:
        time.sleep(0.5)
        issues_url = f"https://api.github.com/repos/{repo['fullName']}/issues?state=open&per_page=3&sort=updated"
        issues = gh_fetch(issues_url)
        if isinstance(issues, list):
            repo["recentOpenIssues"] = [
                {
                    "title": iss.get("title"),
                    "htmlUrl": iss.get("html_url"),
                    "updatedAt": iss.get("updated_at"),
                    "comments": iss.get("comments"),
                }
                for iss in issues
                if "pull_request" not in iss
            ][:3]
        # Quick Apify cross-check using repo short name
        short_term = repo["fullName"].split("/")[-1].replace("-", " ").replace("_", " ")
        short_term = short_term.replace("scraper", "").replace("api", "").strip()
        if short_term:
            repo["apifySupplyCheck"] = apify_store_quick_check(short_term[:40])

    payload = {
        "meta": {
            "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "queriesRun": len(QUERIES),
            "filteredReposCount": len(candidates),
            "issuesInspectedCount": len(top_for_issues),
        },
        "repos": candidates,
    }
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(candidates)} repos to {OUTPUT_PATH}")
    for r in top_for_issues[:10]:
        print(f"  {r['fullName']} | stars={r['stars']} | issues={r['openIssuesCount']} | pushed={r['pushedAt'][:10]} | {r['htmlUrl']}")


if __name__ == "__main__":
    main()
