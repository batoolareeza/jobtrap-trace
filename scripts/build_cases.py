"""End-to-end CLI: score records, build graph, run giant-blob guard, export case files.

Usage:
    python scripts/build_cases.py --records data/work/records.jsonl --out-dir data/work/cases --top 5
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jobtrap.blob_guard import apply_blob_guard, evaluate_linking  # noqa: E402
from jobtrap.case_file import build_case_data, export_case_html, export_case_json, export_case_stix  # noqa: E402
from jobtrap.graph import build_graph, connected_components  # noqa: E402
from jobtrap.rules import score_record  # noqa: E402
from jobtrap.schemes import classify_record  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default="data/work/records.jsonl")
    ap.add_argument("--gt", default=None)
    ap.add_argument("--out-dir", default="data/work/cases")
    ap.add_argument("--threshold", type=float, default=0.7)
    ap.add_argument("--top", type=int, default=5)
    args = ap.parse_args()

    records = [json.loads(l) for l in Path(args.records).read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in records:
        r["risk"] = score_record(r)
        r["scheme"] = classify_record(r)

    graph = build_graph(records)
    before_comps = connected_components(graph)
    guarded = apply_blob_guard(graph, threshold=args.threshold)
    after_comps = guarded["components"]
    print("Blob guard summary:", json.dumps(guarded["report"], indent=2))

    gt_path = Path(args.gt) if args.gt else None
    if gt_path and gt_path.exists():
        gt_map = {row["file"]: row["op_id"] for row in csv.DictReader(open(gt_path, encoding="utf-8"))}
        truth = {r["ad_id"]: gt_map.get(r.get("original_file", ""), "") for r in records}
        print("Linking before guard:", evaluate_linking(before_comps, truth))
        print("Linking after guard :", evaluate_linking(after_comps, truth))

    ads_by_id = {r["ad_id"]: r for r in records}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    exported = 0
    for comp in after_comps:
        if comp["size"] < 2 or exported >= args.top:
            continue
        case = build_case_data(comp, ads_by_id)
        gid = comp["group_id"]
        export_case_json(case, out_dir / f"{gid}.json")
        export_case_html(case, out_dir / f"{gid}.html")
        export_case_stix(case, out_dir / f"{gid}.stix.json")
        exported += 1
    print(f"Exported {exported} case files (JSON + HTML + STIX) to {out_dir}")


if __name__ == "__main__":
    main()
