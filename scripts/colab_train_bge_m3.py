"""Colab training script for BAAI/bge-m3 + LR + XGBoost + FFNN + DistilBERT (Day 3).

Upload data/work/weak_dataset.csv (exported with masked_text & weak_label) and
optionally data/real_labels.csv to Google Colab (T4 GPU runtime), then run:
    pip install -q sentence-transformers transformers torch scikit-learn xgboost
    python scripts/colab_train_bge_m3.py --train-csv weak_dataset.csv --out-dir colab_out
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np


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

    ap = argparse.ArgumentParser()
    ap.add_argument("--train-csv", required=True)
    ap.add_argument("--real-csv", default=None)
    ap.add_argument("--out-dir", default="colab_out")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = list(csv.DictReader(open(args.train_csv, encoding="utf-8")))
    texts = [r["masked_text"] for r in rows]
    labels = np.array([int(r["weak_label"]) for r in rows], dtype=int)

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
    probs = {
        "logreg": lr.predict_proba(X_te)[:, 1],
        "xgboost": xgb.predict_proba(X_te)[:, 1],
    }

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
    with torch.no_grad():
        probs["ffnn"] = torch.sigmoid(ffnn(torch.tensor(X_te, dtype=torch.float32).to(device)).squeeze(-1)).cpu().numpy()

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
    bert.eval()
    enc_te = tok(te_texts, padding=True, truncation=True, max_length=192, return_tensors="pt")
    with torch.no_grad():
        bert_probs = []
        for start in range(0, len(te_texts), 32):
            batch = {k: v[start:start + 32].to(device) for k, v in enc_te.items()}
            logits = bert(**batch).logits
            bert_probs.append(torch.softmax(logits, dim=-1)[:, 1].cpu().numpy())
    probs["distilbert"] = np.concatenate(bert_probs)

    # 5. Majority vote ensemble
    votes = np.vstack([(p >= 0.5).astype(int) for p in probs.values()])
    ens_pred = (votes.mean(axis=0) >= 0.5).astype(int)
    ens_prob = np.vstack(list(probs.values())).mean(axis=0)
    metrics = {
        "precision": round(float(precision_score(y_te, ens_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_te, ens_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_te, ens_pred, zero_division=0)), 4),
        "accuracy": round(float(accuracy_score(y_te, ens_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_te, ens_prob)), 4),
    }
    (out_dir / "colab_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("Colab 4-model ensemble:", metrics)


if __name__ == "__main__":
    main()
