import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
INPUT_PATH = DATA_DIR / "scoring_input.json"
OUTPUT_PATH = DATA_DIR / "scored_results.json"

KILL_FILTER_NAMES = {
    "zero_demand_proof",
    "healthy_entrenched_giant",
    "egypt_pdpl_violation",
    "one_off_consumer_curiosity",
}

MAX_WEIGHTS = {
    "demand_proof": 25,
    "supply_weakness": 25,
    "recurring_b2b_mcp": 20,
    "compute_margin_speed": 20,
    "search_seo_clarity": 10,
}


def validate_scores(scores: dict, cid: str) -> int:
    total = 0
    for k, max_v in MAX_WEIGHTS.items():
        if k not in scores:
            raise ValueError(f"Candidate {cid} missing score field '{k}'")
        val = scores[k]
        if not isinstance(val, int) or val < 0 or val > max_v:
            raise ValueError(f"Candidate {cid} field '{k}'={val} out of bounds 0..{max_v}")
        total += val
    return total


def detect_auto_kill(item: dict) -> list[str]:
    reasons = list(item.get("kill_filters") or [])
    for r in reasons:
        if r not in KILL_FILTER_NAMES:
            raise ValueError(f"Unknown kill_filter '{r}' on {item.get('id')}")

    users = item.get("top_incumbent_users")
    sr = item.get("top_incumbent_success_rate")
    dsm = item.get("top_incumbent_days_since_modified")
    if (
        isinstance(users, (int, float)) and users > 10000
        and isinstance(sr, (int, float)) and sr > 95
        and isinstance(dsm, (int, float)) and dsm <= 30
    ):
        if "healthy_entrenched_giant" not in reasons:
            reasons.append("healthy_entrenched_giant")

    if item.get("pdpl_violation") is True and "egypt_pdpl_violation" not in reasons:
        reasons.append("egypt_pdpl_violation")

    return reasons


def main():
    if not INPUT_PATH.exists():
        print(f"Missing {INPUT_PATH}", file=sys.stderr)
        sys.exit(1)

    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)

    candidates = raw.get("candidates") or []
    survivors = []
    rejected = []

    for item in candidates:
        cid = item["id"]
        kills = detect_auto_kill(item)
        scores = item.get("scores") or {}
        if kills:
            rejected.append({
                "id": cid,
                "name": item["name"],
                "lane": item["lane"],
                "kill_filters": kills,
                "reject_reason": item.get("reject_reason") or ", ".join(kills),
                "receipt_urls": item.get("receipt_urls") or [],
            })
            continue

        total = validate_scores(scores, cid)
        survivors.append({
            "id": cid,
            "name": item["name"],
            "lane": item["lane"],
            "target_url": item.get("target_url"),
            "scores": scores,
            "total_score": total,
            "top_incumbent_slug": item.get("top_incumbent_slug"),
            "top_incumbent_users": item.get("top_incumbent_users"),
            "top_incumbent_success_rate": item.get("top_incumbent_success_rate"),
            "top_incumbent_days_since_modified": item.get("top_incumbent_days_since_modified"),
            "top_incumbent_price_per_1k": item.get("top_incumbent_price_per_1k"),
            "receipt_urls": item.get("receipt_urls") or [],
            "notes": item.get("notes", ""),
        })

    survivors.sort(
        key=lambda x: (
            x["total_score"],
            x["scores"]["supply_weakness"],
            x["scores"]["demand_proof"],
        ),
        reverse=True,
    )
    for idx, s in enumerate(survivors, 1):
        s["rank"] = idx

    out = {
        "survivorCount": len(survivors),
        "rejectedCount": len(rejected),
        "survivors": survivors,
        "rejected": rejected,
    }
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print("=== TOP SURVIVORS ===")
    print("| Rank | Target | Lane | Total | Demand | Supply | B2B/MCP | Margin | SEO |")
    print("|---:|---|---|---:|---:|---:|---:|---:|---:|")
    for s in survivors:
        sc = s["scores"]
        print(
            f"| {s['rank']} | {s['name']} | {s['lane']} | **{s['total_score']}** | "
            f"{sc['demand_proof']} | {sc['supply_weakness']} | {sc['recurring_b2b_mcp']} | "
            f"{sc['compute_margin_speed']} | {sc['search_seo_clarity']} |"
        )
    print("\n=== REJECTED GRAVEYARD ===")
    for r in rejected:
        print(f"- {r['name']} ({r['lane']}): {r['kill_filters']} -> {r['reject_reason']}")


if __name__ == "__main__":
    main()
