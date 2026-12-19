"""Score existing records.jsonl with Day 2 rules and scheme classification.

Usage:
    python scripts/score_records.py --records data/work/records.jsonl
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jobtrap.rules import score_record  # noqa: E402
from jobtrap.schemes import classify_record  # noqa: E402


def score_records_file(records_path: Path, out_path: Path | None = None) -> list[dict]:
    out_path = out_path or records_path
    with open(records_path, encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    for r in records:
        r["risk"] = score_record(r)
        r["scheme"] = classify_record(r)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return records


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default="data/work/records.jsonl")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    records = score_records_file(Path(args.records), Path(args.out) if args.out else None)
    high = sum(1 for r in records if r["risk"]["score"] >= 50)
    schemes = Counter(r["scheme"]["type"] for r in records)
    print(f"Scored {len(records)} records ({high} with risk >= 50)")
    print("Schemes:", dict(schemes))


if __name__ == "__main__":
    main()
