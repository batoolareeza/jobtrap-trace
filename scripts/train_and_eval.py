"""Train weak-label models and evaluate on synthetic + optional hand-labelled real data.

Usage:
    python scripts/train_and_eval.py --records data/work/records.jsonl --gt data/synthetic/ground_truth.csv
    python scripts/train_and_eval.py --records data/work/records.jsonl --real-csv data/real_labels.csv
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jobtrap.models import (  # noqa: E402
    evaluate_binary,
    majority_vote,
    make_tfidf_features,
    predict_proba_models,
    train_tabular_models,
)
from jobtrap.weak_labels import assign_weak_labels, mask_selectors  # noqa: E402


def _load_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _load_real_csv(path: Path, label_col: str = "label") -> tuple[list[str], np.ndarray]:
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            val = (row.get(label_col) or "").strip()
            if val in {"0", "1"}:
                texts.append(mask_selectors(row.get("text", "")))
                labels.append(int(val))
    return texts, np.asarray(labels, dtype=int)


def _stratified_split(labels: np.ndarray, test_size: float = 0.25, seed: int = 42):
    rng = np.random.default_rng(seed)
    tr_idx, te_idx = [], []
    for cls in np.unique(labels):
        idx = np.where(labels == cls)[0]
        rng.shuffle(idx)
        cut = max(1, int(round(len(idx) * test_size)))
        te_idx.extend(idx[:cut].tolist())
        tr_idx.extend(idx[cut:].tolist())
    return np.array(sorted(tr_idx)), np.array(sorted(te_idx))


def run_evaluation(
    records_path: Path,
    gt_csv: Path | None = None,
    real_csv: Path | None = None,
    real_label_col: str = "label",
    embeddings_path: Path | None = None,
    out_json: Path | None = None,
    export_weak_csv: Path | None = None,
) -> dict:
    records = _load_jsonl(records_path)
    text_records = [r for r in records if (r.get("text") or "").strip()]
    weak = assign_weak_labels(text_records)
    if export_weak_csv:
        export_weak_csv.parent.mkdir(parents=True, exist_ok=True)
        with open(export_weak_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["ad_id", "weak_label", "masked_text", "reused_selector", "bad_licence", "flag_count"])
            w.writeheader()
            for row in weak:
                w.writerow({k: row[k] for k in w.fieldnames})
    texts = [w["masked_text"] for w in weak]
    y_weak = np.asarray([w["weak_label"] for w in weak], dtype=int)

    if gt_csv and gt_csv.exists():
        gt_map = {r["file"]: int(r["label_risky"]) for r in csv.DictReader(open(gt_csv, encoding="utf-8"))}
        y_gold = np.asarray([gt_map[r["original_file"]] for r in text_records], dtype=int)
    else:
        y_gold = y_weak

    tr_idx, te_idx = _stratified_split(y_weak, test_size=0.25, seed=42)

    if embeddings_path and embeddings_path.exists():
        emb = np.load(embeddings_path)
        X_train, X_test, vec = emb[tr_idx], emb[te_idx], None
    else:
        train_texts = [texts[i] for i in tr_idx]
        test_texts = [texts[i] for i in te_idx]
        vec, X_train, X_test = make_tfidf_features(train_texts, test_texts)

    models = train_tabular_models(X_train, y_weak[tr_idx])
    probs_syn = predict_proba_models(models, X_test)
    pred_syn, prob_syn = majority_vote(probs_syn)

    report = {
        "n_text_records": len(text_records),
        "weak_positives": int(y_weak.sum()),
        "synthetic_test": {
            "per_model": {
                k: evaluate_binary(y_gold[te_idx], (p >= 0.5).astype(int), p)
                for k, p in probs_syn.items()
            },
            "ensemble": evaluate_binary(y_gold[te_idx], pred_syn, prob_syn),
        },
    }

    if real_csv and real_csv.exists() and vec is not None:
        real_texts, y_real = _load_real_csv(real_csv, label_col=real_label_col)
        if len(real_texts):
            X_real = vec.transform(real_texts)
            probs_real = predict_proba_models(models, X_real)
            pred_real, prob_real = majority_vote(probs_real)
            report["real_test"] = {
                "per_model": {
                    k: evaluate_binary(y_real, (p >= 0.5).astype(int), p)
                    for k, p in probs_real.items()
                },
                "ensemble": evaluate_binary(y_real, pred_real, prob_real),
            }

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default="data/work/records.jsonl")
    ap.add_argument("--gt", default="data/synthetic/ground_truth.csv")
    ap.add_argument("--real-csv", default=None)
    ap.add_argument("--real-label-col", default="label")
    ap.add_argument("--embeddings", default=None)
    ap.add_argument("--out", default="data/work/model_eval.json")
    ap.add_argument("--export-weak", default="data/work/weak_dataset.csv")
    args = ap.parse_args()

    res = run_evaluation(
        Path(args.records),
        Path(args.gt) if args.gt else None,
        Path(args.real_csv) if args.real_csv else None,
        real_label_col=args.real_label_col,
        embeddings_path=Path(args.embeddings) if args.embeddings else None,
        out_json=Path(args.out),
        export_weak_csv=Path(args.export_weak) if args.export_weak else None,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
