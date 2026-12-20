"""Classifiers, majority-vote ensemble, and evaluation metrics (Day 3, report P4).

Implemented using NumPy, SciPy, and XGBoost (no scikit-learn C-extensions so
everything runs cleanly under Windows Application Control as well as Linux).
Precomputed BAAI/bge-m3 embeddings or DistilBERT probabilities from Colab plug
straight into the same training and majority-vote API.
"""
import math
import pickle
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import xgboost as xgb
from scipy.optimize import minimize

_TOKEN_RE = re.compile(r"\w+|<\w+>", re.U)


def _tokenize(text: str) -> list[str]:
    tokens = _TOKEN_RE.findall((text or "").lower())
    bigrams = [f"{a}_{b}" for a, b in zip(tokens, tokens[1:])]
    return tokens + bigrams


class TfidfEmbedder:
    """Lightweight sublinear TF-IDF vectorizer (unigrams + bigrams, L2-normalised)."""

    def __init__(self, max_features: int = 3000):
        self.max_features = max_features
        self.vocab: dict[str, int] = {}
        self.idf: np.ndarray = np.array([])

    def fit(self, texts: list[str]) -> "TfidfEmbedder":
        df: Counter[str] = Counter()
        tf_total: Counter[str] = Counter()
        for t in texts:
            toks = _tokenize(t)
            tf_total.update(toks)
            df.update(set(toks))
        top = [tok for tok, _ in tf_total.most_common(self.max_features)]
        self.vocab = {tok: i for i, tok in enumerate(top)}
        n_docs = max(1, len(texts))
        self.idf = np.array(
            [math.log((1.0 + n_docs) / (1.0 + df[tok])) + 1.0 for tok in top],
            dtype=np.float32,
        )
        return self

    def transform(self, texts: list[str]) -> np.ndarray:
        X = np.zeros((len(texts), len(self.vocab)), dtype=np.float32)
        for row, t in enumerate(texts):
            counts = Counter(_tokenize(t))
            for tok, cnt in counts.items():
                idx = self.vocab.get(tok)
                if idx is not None:
                    X[row, idx] = (1.0 + math.log(cnt)) * self.idf[idx]
        norms = np.linalg.norm(X, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return X / norms

    def fit_transform(self, texts: list[str]) -> np.ndarray:
        return self.fit(texts).transform(texts)


def make_tfidf_features(
    train_texts: list[str],
    eval_texts: list[str] | None = None,
    max_features: int = 3000,
):
    """Fit unigram+bigram TF-IDF features on masked texts."""
    vec = TfidfEmbedder(max_features=max_features)
    X_train = vec.fit_transform(train_texts)
    X_eval = vec.transform(eval_texts) if eval_texts is not None else None
    return vec, X_train, X_eval


def _sigmoid(z: np.ndarray) -> np.ndarray:
    z = np.clip(z, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


class LogisticClassifier:
    """L2-regularised logistic regression optimised with SciPy L-BFGS-B."""

    def __init__(self, reg: float = 1.0):
        self.reg = reg
        self.w: np.ndarray = np.array([])
        self.b: float = 0.0

    def fit(self, X: np.ndarray, y: np.ndarray) -> "LogisticClassifier":
        X = np.asarray(X, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        n, d = X.shape
        pos = max(1.0, float((y == 1).sum()))
        neg = max(1.0, float((y == 0).sum()))
        weights = np.where(y == 1, n / (2.0 * pos), n / (2.0 * neg))

        def loss_and_grad(params: np.ndarray):
            w, b = params[:-1], params[-1]
            p = _sigmoid(X @ w + b)
            eps = 1e-12
            loss = -np.mean(weights * (y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))
            loss += 0.5 * self.reg * float(np.sum(w * w)) / n
            diff = weights * (p - y) / n
            grad_w = X.T @ diff + (self.reg / n) * w
            grad_b = float(np.sum(diff))
            return float(loss), np.append(grad_w, grad_b)

        res = minimize(loss_and_grad, np.zeros(d + 1, dtype=np.float64), jac=True, method="L-BFGS-B")
        self.w = res.x[:-1]
        self.b = float(res.x[-1])
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        p = _sigmoid(np.asarray(X, dtype=np.float64) @ self.w + self.b)
        return np.column_stack([1.0 - p, p])


class SmallFFNN:
    """Compact 1-hidden-layer ReLU neural network trained with Adam in NumPy."""

    def __init__(self, hidden: int = 48, lr: float = 0.01, epochs: int = 80, seed: int = 42):
        self.hidden = hidden
        self.lr = lr
        self.epochs = epochs
        self.seed = seed

    def fit(self, X: np.ndarray, y: np.ndarray) -> "SmallFFNN":
        rng = np.random.default_rng(self.seed)
        X = np.asarray(X, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64).reshape(-1, 1)
        n, d = X.shape
        self.W1 = rng.normal(0.0, math.sqrt(2.0 / max(1, d)), size=(d, self.hidden))
        self.b1 = np.zeros((1, self.hidden))
        self.W2 = rng.normal(0.0, math.sqrt(2.0 / self.hidden), size=(self.hidden, 1))
        self.b2 = np.zeros((1, 1))

        params = [self.W1, self.b1, self.W2, self.b2]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        reg = 1e-4
        pos = max(1.0, float((y == 1).sum()))
        neg = max(1.0, float((y == 0).sum()))
        weights = np.where(y == 1, n / (2.0 * pos), n / (2.0 * neg))

        for step in range(1, self.epochs + 1):
            z1 = X @ self.W1 + self.b1
            h1 = np.maximum(0.0, z1)
            p = _sigmoid(h1 @ self.W2 + self.b2)
            dz2 = weights * (p - y) / n
            dW2 = h1.T @ dz2 + reg * self.W2
            db2 = dz2.sum(axis=0, keepdims=True)
            dh1 = dz2 @ self.W2.T
            dz1 = dh1 * (z1 > 0)
            dW1 = X.T @ dz1 + reg * self.W1
            db1 = dz1.sum(axis=0, keepdims=True)

            grads = [dW1, db1, dW2, db2]
            for i, (param, grad) in enumerate(zip(params, grads)):
                m[i] = 0.9 * m[i] + 0.1 * grad
                v[i] = 0.999 * v[i] + 0.001 * (grad * grad)
                m_hat = m[i] / (1.0 - 0.9 ** step)
                v_hat = v[i] / (1.0 - 0.999 ** step)
                param -= self.lr * m_hat / (np.sqrt(v_hat) + 1e-8)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=np.float64)
        h1 = np.maximum(0.0, X @ self.W1 + self.b1)
        p = _sigmoid(h1 @ self.W2 + self.b2).ravel()
        return np.column_stack([1.0 - p, p])


class BoostedTreeClassifier:
    """XGBoost binary classifier using native DMatrix/train (no sklearn wrapper needed)."""

    def __init__(self, n_estimators: int = 120, max_depth: int = 4, lr: float = 0.1, seed: int = 42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.lr = lr
        self.seed = seed
        self.booster = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "BoostedTreeClassifier":
        y_arr = np.asarray(y, dtype=np.float32)
        pos = max(1.0, float((y_arr == 1).sum()))
        neg = max(1.0, float((y_arr == 0).sum()))
        dtrain = xgb.DMatrix(np.asarray(X, dtype=np.float32), label=y_arr)
        params = {
            "objective": "binary:logistic",
            "eval_metric": "logloss",
            "max_depth": self.max_depth,
            "learning_rate": self.lr,
            "scale_pos_weight": neg / pos,
            "seed": self.seed,
            "verbosity": 0,
        }
        self.booster = xgb.train(params, dtrain, num_boost_round=self.n_estimators)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        p = np.asarray(self.booster.predict(xgb.DMatrix(np.asarray(X, dtype=np.float32))), dtype=float)
        return np.column_stack([1.0 - p, p])


def train_tabular_models(X_train: np.ndarray, y_train: np.ndarray, random_state: int = 42) -> dict[str, Any]:
    """Train LogisticRegression, XGBoost, and a small FFNN on feature matrix X_train."""
    y_arr = np.asarray(y_train, dtype=int)
    logreg = LogisticClassifier(reg=1.0).fit(X_train, y_arr)
    booster = BoostedTreeClassifier(n_estimators=120, max_depth=4, lr=0.1, seed=random_state).fit(X_train, y_arr)
    ffnn = SmallFFNN(hidden=48, lr=0.01, epochs=80, seed=random_state).fit(X_train, y_arr)
    return {"logreg": logreg, "xgboost": booster, "ffnn": ffnn}


def predict_proba_models(models: dict[str, Any], X: np.ndarray) -> dict[str, np.ndarray]:
    """Return positive-class probability arrays for each fitted model."""
    return {name: np.asarray(model.predict_proba(X)[:, 1], dtype=float) for name, model in models.items()}


def majority_vote(
    model_probs: dict[str, np.ndarray],
    threshold: float = 0.5,
) -> tuple[np.ndarray, np.ndarray]:
    """Combine model probabilities via majority vote (ties broken conservatively >= 0.5)."""
    if not model_probs:
        raise ValueError("model_probs must not be empty")
    probs = np.vstack([np.asarray(p, dtype=float) for p in model_probs.values()])
    votes = (probs >= threshold).astype(int)
    y_pred = (votes.mean(axis=0) >= 0.5).astype(int)
    y_prob = probs.mean(axis=0)
    return y_pred, y_prob


def _roc_auc(y_true: np.ndarray, y_score: np.ndarray) -> float | None:
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    diff = pos[:, None] - neg[None, :]
    wins = float((diff > 0).sum()) + 0.5 * float((diff == 0).sum())
    return round(wins / (len(pos) * len(neg)), 4)


def evaluate_binary(
    y_true: np.ndarray | list[int],
    y_pred: np.ndarray | list[int],
    y_prob: np.ndarray | list[float] | None = None,
) -> dict[str, Any]:
    """Compute precision, recall, F1, accuracy, ROC-AUC, and confusion counts."""
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_pred, dtype=int)
    tp = int(((yt == 1) & (yp == 1)).sum())
    fp = int(((yt == 0) & (yp == 1)).sum())
    fn = int(((yt == 1) & (yp == 0)).sum())
    tn = int(((yt == 0) & (yp == 0)).sum())
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    acc = (tp + tn) / len(yt) if len(yt) else 0.0
    roc = _roc_auc(yt, np.asarray(y_prob, dtype=float)) if y_prob is not None else None
    return {
        "n": int(len(yt)),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "accuracy": round(acc, 4),
        "roc_auc": roc,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
    }


def save_model_bundle(path: Path, vectorizer: TfidfEmbedder, models: dict[str, Any], meta: dict | None = None) -> None:
    """Persist fitted TF-IDF vectorizer and ensemble classifiers for UI inference."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump({"vectorizer": vectorizer, "models": models, "meta": meta or {}}, f)


def load_model_bundle(path: Path) -> dict[str, Any]:
    with open(Path(path), "rb") as f:
        return pickle.load(f)


def predict_masked_text(bundle: dict[str, Any], masked_text: str) -> dict[str, Any]:
    """Run all models + majority vote on one masked ad string."""
    X = bundle["vectorizer"].transform([masked_text])
    probs = predict_proba_models(bundle["models"], X)
    y_pred, y_prob = majority_vote(probs)
    return {
        "pred": int(y_pred[0]),
        "probability": round(float(y_prob[0]), 4),
        "per_model": {k: round(float(v[0]), 4) for k, v in probs.items()},
    }
