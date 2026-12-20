"""Colab training script for BAAI/bge-m3 + LR + XGBoost + FFNN + DistilBERT (Day 3).

Run on Google Colab (T4 GPU runtime):
    pip install -q sentence-transformers transformers torch scikit-learn xgboost
    python scripts/colab_train_bge_m3.py --train-csv data/work/weak_dataset.csv --out-dir colab_out
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np


def _eval_dict(y_true, y_pred, y_prob, metrics_fns):
    precision_score, recall_score, f1_score, accuracy_score, roc_auc_score = metrics_fns
    roc = round(float(roc_auc_score(y_true, y_prob)), 4) if len(np.unique(y_true)) > 1 else None
    return {
        "n": int(len(y_true)),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "roc_auc": roc,
    }


def _bert_probs(bert, tok, texts, device):
    import torch

    bert.eval()
    enc = tok(texts, padding=True, truncation=True, max_length=192, return_tensors="pt")
    chunks = []
    with torch.no_grad():
        for start in range(0, len(texts), 32):
            batch = {k: v[start:start + 32].to(device) for k, v in enc.items()}
            logits = bert(**batch).logits
            chunks.append(torch.softmax(logits, dim=-1)[:, 1].cpu().numpy())
    return np.concatenate(chunks)


def main() -> None:
    import torch
    import torch.nn as nn
    from sentence_transformers import SentenceTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
    from sklearn.model_selection import train_test_split
    from torch.utils.data import DataLoader, TensorDataset
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from xgboost import XGBClassifier

    metrics_fns = (precision_score, recall_score, f1_score, accuracy_score, roc_auc_score)

    ap = argparse.ArgumentParser()
    ap.add_argument("--train-csv", required=True)
    ap.add_argument("--emscad-csv", default=None)
    ap.add_argument("--real-csv", default=None)
    ap.add_argument("--real-label-col", default="label_1")
    ap.add_argument("--out-dir", default="colab_out")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = list(csv.DictReader(open(args.train_csv, encoding="utf-8")))
    texts = [r["masked_text"] for r in rows]
    labels = [int(r["weak_label"]) for r in rows]
    if args.emscad_csv and Path(args.emscad_csv).exists():
        from scripts.train_emscad import load_emscad

        em_texts, em_y = load_emscad(Path(args.emscad_csv))
        texts.extend(em_texts)
        labels.extend(em_y.tolist())
    labels = np.array(labels, dtype=int)

    tr_idx, te_idx = train_test_split(np.arange(len(texts)), test_size=0.2, random_state=42, stratify=labels)
    tr_texts = [texts[i] for i in tr_idx]
    te_texts = [texts[i] for i in te_idx]
    y_tr, y_te = labels[tr_idx], labels[te_idx]

    # 1. Multilingual BGE-M3 embeddings
    embedder = SentenceTransformer("BAAI/bge-m3")
    X_tr = embedder.encode(tr_texts, normalize_embeddings=True, show_progress_bar=True)
    X_te = embedder.encode(te_texts, normalize_embeddings=True, show_progress_bar=True)
    np.save(out_dir / "bge_m3_train.npy", X_tr)
    np.save(out_dir / "bge_m3_test.npy", X_te)

    # 2. Logistic Regression + XGBoost
    lr = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42).fit(X_tr, y_tr)
    xgb = XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.08, eval_metric="logloss", random_state=42).fit(X_tr, y_tr)

    # 3. Small PyTorch FFNN on BGE-M3 embeddings
    device = "cuda" if torch.cuda.is_available() else "cpu"
    ffnn = nn.Sequential(
        nn.Linear(X_tr.shape[1], 128), nn.ReLU(), nn.Dropout(0.2), nn.Linear(128, 1)
    ).to(device)
    opt = torch.optim.AdamW(ffnn.parameters(), lr=1e-3)
    loss_fn = nn.BCEWithLogitsLoss()
    ds = TensorDataset(torch.tensor(X_tr, dtype=torch.float32), torch.tensor(y_tr, dtype=torch.float32))
    for _ in range(15):
        for xb, yb in DataLoader(ds, batch_size=32, shuffle=True):
            opt.zero_grad()
            loss_fn(ffnn(xb.to(device)).squeeze(-1), yb.to(device)).backward()
            opt.step()

    # 4. Multilingual DistilBERT
    tok = AutoTokenizer.from_pretrained("distilbert-base-multilingual-cased")
    bert = AutoModelForSequenceClassification.from_pretrained("distilbert-base-multilingual-cased", num_labels=2).to(device)
    bert_opt = torch.optim.AdamW(bert.parameters(), lr=2e-5)
    enc_tr = tok(tr_texts, padding=True, truncation=True, max_length=192, return_tensors="pt")
    bert.train()
    for _ in range(3):
        for start in range(0, len(tr_texts), 16):
            batch = {k: v[start:start + 16].to(device) for k, v in enc_tr.items()}
            yb = torch.tensor(y_tr[start:start + 16], dtype=torch.long, device=device)
            bert_opt.zero_grad()
            bert(**batch, labels=yb).loss.backward()
            bert_opt.step()

    def _score_split(X_emb, split_texts, y_true):
        with torch.no_grad():
            ffnn_p = torch.sigmoid(ffnn(torch.tensor(X_emb, dtype=torch.float32).to(device)).squeeze(-1)).cpu().numpy()
        probs = {
            "logreg": lr.predict_proba(X_emb)[:, 1],
            "xgboost": xgb.predict_proba(X_emb)[:, 1],
            "ffnn": ffnn_p,
            "distilbert": _bert_probs(bert, tok, split_texts, device),
        }
        votes = np.vstack([(p >= 0.5).astype(int) for p in probs.values()])
        ens_pred = (votes.mean(axis=0) >= 0.5).astype(int)
        ens_prob = np.vstack(list(probs.values())).mean(axis=0)
        return {
            "per_model": {k: _eval_dict(y_true, (p >= 0.5).astype(int), p, metrics_fns) for k, p in probs.items()},
            "ensemble": _eval_dict(y_true, ens_pred, ens_prob, metrics_fns),
        }

    results = {"synthetic_test": _score_split(X_te, te_texts, y_te)}

    if args.real_csv and Path(args.real_csv).exists():
        from jobtrap.weak_labels import mask_selectors

        real_rows = [
            r for r in csv.DictReader(open(args.real_csv, encoding="utf-8"))
            if (r.get(args.real_label_col) or "").strip() in {"0", "1"}
        ]
        if real_rows:
            r_texts = [mask_selectors(r.get("text", "")) for r in real_rows]
            r_y = np.array([int(r[args.real_label_col].strip()) for r in real_rows], dtype=int)
            X_real = embedder.encode(r_texts, normalize_embeddings=True, show_progress_bar=True)
            results["real_test"] = _score_split(X_real, r_texts, r_y)

    (out_dir / "colab_metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
