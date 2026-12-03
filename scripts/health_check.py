import datetime
import json
import os
import sys
import urllib.error
import urllib.request

USERNAME = "iomz"
SLUGS = [
    "greenhouse-jobs-mcp-scraper",
    "ashby-lever-jobs-mcp",
    "ted-europa-tenders-mcp",
    "sam-gov-contracts-mcp",
    "etimad-saudi-tenders-mcp",
    "salla-store-catalog-mcp",
    "importyeti-suppliers-mcp",
    "clutch-agencies-mcp-scraper",
    "shopify-store-catalog-mcp",
    "sec-edgar-form-d-mcp",
    "uk-gov-tenders-mcp",
]


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "iomz-health-monitor/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:
        return None, str(e)


def main() -> int:
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    print(f"=== Apify Portfolio Health & Visibility Check ({now}) ===")
    st_store, d_store = fetch(f"https://api.apify.com/v2/store?username={USERNAME}&limit=50")
    store_items = ((d_store or {}).get("data") or {}).get("items", []) if isinstance(d_store, dict) else []
    print(
        f"Public Store API (username={USERNAME}, no includeUnrunnableActors): "
        f"HTTP {st_store} -> {len(store_items)} indexed Actors"
    )
    for it in store_items:
        print(f"  [INDEXED] {it.get('username')}/{it.get('name')} | users={(it.get('stats') or {}).get('totalUsers')}")

    alerts: list[str] = []
    if st_store != 200 or len(store_items) < len(SLUGS):
        alerts.append(
            f"Store indexing mismatch: expected {len(SLUGS)} indexed Actors, got {len(store_items)} (HTTP {st_store})"
        )

    summary_rows: list[str] = []
    print("\nPer-Actor Public API Status:")
    for slug in SLUGS:
        st, d = fetch(f"https://api.apify.com/v2/acts/{USERNAME}~{slug}")
        if st != 200 or not isinstance(d, dict) or not d.get("data"):
            print(f"  [PRIVATE/UNPUBLISHED] {slug} (HTTP {st})")
            alerts.append(f"{slug}: not publicly reachable (HTTP {st})")
            summary_rows.append(f"| `{slug}` | PRIVATE (HTTP {st}) | - | - | - | - |")
            continue
        dd = d["data"]
        stats = dd.get("stats") or {}
        rs = stats.get("publicActorRunStats30Days") or {}
        total_r = rs.get("TOTAL") or 0
        succ_r = rs.get("SUCCEEDED") or 0
        sr = round((succ_r / total_r) * 100, 2) if total_r > 0 else None
        notice = dd.get("notice")
        cats = dd.get("categories") or []
        users = stats.get("totalUsers") or 0
        u30 = stats.get("totalUsers30Days") or 0
        has_pic = bool(dd.get("pictureUrl"))
        print(
            f"  [PUBLIC] {slug:30s} | users={users:3d} (30d={u30:2d}) | runs30d={total_r:3d} | "
            f"sr={str(sr):>6s}% | notice={notice} | icon={has_pic} | cats={cats}"
        )
        summary_rows.append(
            f"| `{slug}` | PUBLIC | {users} ({u30}) | {total_r} | {sr if sr is not None else 'N/A'}% | {notice} |"
        )
        if notice and notice != "NONE":
            alerts.append(f"{slug}: notice={notice}")
        if sr is not None and sr < 95.0:
            alerts.append(f"{slug}: 30d success rate dropped to {sr}% ({succ_r}/{total_r})")

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as f:
            f.write(f"## Apify Portfolio Health Check (`{now}`)\n\n")
            f.write(f"- **Indexed in Store (`username={USERNAME}`):** {len(store_items)}/{len(SLUGS)}\n\n")
            f.write("| Actor | Visibility | Users (30d) | Runs (30d) | Success Rate | Notice |\n")
            f.write("|---|---|---:|---:|---:|---|\n")
            for row in summary_rows:
                f.write(row + "\n")
            if alerts:
                f.write("\n### Alerts\n")
                for a in alerts:
                    f.write(f"- {a}\n")

    if alerts:
        print("\n[ALERTS]")
        for a in alerts:
            print("  !", a)
        return 2
    print(f"\nAll {len(SLUGS)} published Actors healthy & indexed (zero maintenance notices, >=95% SR).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
