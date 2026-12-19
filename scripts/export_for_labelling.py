"""Export records to CSV for two-person hand labelling (SPEC Day 2).

Usage:
    python scripts/export_for_labelling.py --records data/work/records.jsonl --out data/labelling_batch.csv --n 200
"""
import argparse
import csv
import json
import random
from pathlib import Path

FIELDNAMES = [
    "ad_id",
    "platform",
    "kind",
    "beoe_status",
    "risk_score",
    "suggested_scheme",
    "text",
    "label_1",
    "scheme_1",
    "label_2",
    "scheme_2",
    "notes",
]


def load_records(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def export_csv(
    records: list[dict],
    out_path: Path,
    n: int | None = None,
    seed: int = 42,
    min_risk: int = 0,
) -> int:
    """Write a CSV with ad_id, text, context fields, and empty columns for two labellers."""
    pool = [r for r in records if int((r.get("risk") or {}).get("score", 0)) >= min_risk]
    if n is not None and n < len(pool):
        pool = random.Random(seed).sample(pool, n)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for r in pool:
            writer.writerow({
                "ad_id": r.get("ad_id", ""),
                "platform": r.get("platform") or "",
                "kind": r.get("kind") or "",
                "beoe_status": (r.get("beoe") or {}).get("status", ""),
                "risk_score": (r.get("risk") or {}).get("score", ""),
                "suggested_scheme": (r.get("scheme") or {}).get("type", ""),
                "text": r.get("text", ""),
                "label_1": "",
                "scheme_1": "",
                "label_2": "",
                "scheme_2": "",
                "notes": "",
            })
    return len(pool)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default="data/work/records.jsonl")
    ap.add_argument("--out", default="data/labelling_batch.csv")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-risk", type=int, default=0)
    args = ap.parse_args()

    records = load_records(Path(args.records))
    count = export_csv(records, Path(args.out), n=args.n, seed=args.seed, min_risk=args.min_risk)
    print(f"Exported {count} ads for labelling to {args.out}")


if __name__ == "__main__":
    main()
