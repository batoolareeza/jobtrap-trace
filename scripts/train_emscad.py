"""Train and evaluate JobTrap Trace models on the 17.8k EMSCAD fake_job_postings dataset
and build a combined JobTrap + EMSCAD ensemble bundle for live UI triage.

Usage:
    python scripts/train_emscad.py --emscad data/external/fake_job_postings.csv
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
    save_model_bundle,
    train_tabular_models,
)
from jobtrap.weak_labels import mask_selectors  # noqa: E402

TEXT_FIELDS = (
    "title",
    "location",
    "department",
    "salary_range",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "employment_type",
    "required_experience",
    "required_education",
)


def emscad_row_to_text(row: dict[str, str]) -> str:
    """Combine EMSCAD job posting fields and mask contact selectors."""
    parts = [f"{k}: {row[k].strip()}" for k in TEXT_FIELDS if (row.get(k) or "").strip()]
    if row.get("has_company_logo") == "0":
        parts.append("no_company_logo")
    if row.get("has_questions") == "0":
        parts.append("no_screening_questions")
    if row.get("telecommuting") == "1":
        parts.append("remote_telecommuting")
    return mask_selectors(" | ".join(parts))


def load_emscad(path: Path) -> tuple[list[str], np.ndarray]:
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            val = (row.get("fraudulent") or "").strip()
            if val in {"0", "1"}:
                texts.append(emscad_row_to_text(row))
                labels.append(int(val))
    return texts, np.asarray(labels, dtype=int)


def _stratified_split(labels: np.ndarray, test_size: float = 0.2, seed: int = 42):
    rng = np.random.default_rng(seed)
    tr_idx, te_idx = [], []
    for cls in np.unique(labels):
        idx = np.where(labels == cls)[0]
        rng.shuffle(idx)
        cut = max(1, int(round(len(idx) * test_size)))
        te_idx.extend(idx[:cut].tolist())
        tr_idx.extend(idx[cut:].tolist())
    return np.array(sorted(tr_idx)), np.array(sorted(te_idx))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--emscad", default="data/external/fake_job_postings.csv")
    ap.add_argument("--weak", default="data/work/weak_dataset.csv")
    ap.add_argument("--out-eval", default="data/work/emscad_eval.json")
    ap.add_argument("--out-bundle", default="data/work/trained_ensemble.pkl")
    args = ap.parse_args()

    em_texts, em_y = load_emscad(Path(args.emscad))
    tr_idx, te_idx = _stratified_split(em_y, test_size=0.2, seed=42)
    vec_em, X_tr, X_te = make_tfidf_features(
        [em_texts[i] for i in tr_idx],
        [em_texts[i] for i in te_idx],
        max_features=3500,
    )
    em_models = train_tabular_models(X_tr, em_y[tr_idx], random_state=42)
    em_probs = predict_proba_models(em_models, X_te)
    em_pred, em_prob = majority_vote(em_probs)

    eval_report = {
        "dataset": "fake_job_postings (EMSCAD)",
        "total_rows": int(len(em_y)),
        "positives": int(em_y.sum()),
        "negatives": int((em_y == 0).sum()),
        "train_rows": int(len(tr_idx)),
        "test_rows": int(len(te_idx)),
        "per_model": {
            k: evaluate_binary(em_y[te_idx], (p >= 0.5).astype(int), p)
            for k, p in em_probs.items()
        },
        "ensemble": evaluate_binary(em_y[te_idx], em_pred, em_prob),
    }

    # Build a compact combined model (EMSCAD training slice + Pakistani weak_dataset)
    # for live UI inference without leaking EMSCAD test rows.
    rng = np.random.default_rng(42)
    tr_pos = tr_idx[em_y[tr_idx] == 1]
    tr_neg = tr_idx[em_y[tr_idx] == 0]
    neg_sample = rng.choice(tr_neg, size=min(len(tr_neg), len(tr_pos) * 3), replace=False)
    em_bal = np.concatenate([tr_pos, neg_sample])

    comb_texts = [em_texts[i] for i in em_bal]
    comb_y = em_y[em_bal].tolist()

    weak_path = Path(args.weak)
    if weak_path.exists():
        weak_rows = list(csv.DictReader(open(weak_path, encoding="utf-8")))
        for r in weak_rows:
            comb_texts.append(r["masked_text"])
            comb_y.append(int(r["weak_label"]))

    vec_comb, X_comb, _ = make_tfidf_features(comb_texts, max_features=3000)
    comb_models = train_tabular_models(X_comb, np.asarray(comb_y, dtype=int), random_state=42)

    X_em_test_comb = vec_comb.transform([em_texts[i] for i in te_idx])
    comb_probs = predict_proba_models(comb_models, X_em_test_comb)
    comb_pred, comb_prob = majority_vote(comb_probs)
    eval_report["combined_model_on_emscad_test"] = evaluate_binary(em_y[te_idx], comb_pred, comb_prob)

    out_eval = Path(args.out_eval)
    out_eval.parent.mkdir(parents=True, exist_ok=True)
    out_eval.write_text(json.dumps(eval_report, indent=2), encoding="utf-8")

    save_model_bundle(
        Path(args.out_bundle),
        vec_comb,
        comb_models,
        meta={"trained_rows": len(comb_y), "emscad_test_f1": eval_report["combined_model_on_emscad_test"]["f1"]},
    )
    print(json.dumps(eval_report, indent=2))
    print("Saved model bundle:", args.out_bundle, Path(args.out_bundle).stat().st_size, "bytes")


if __name__ == "__main__":
    main()
