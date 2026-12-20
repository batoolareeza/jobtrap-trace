# JobTrap Trace — Evaluation Summary (Report Section 8.3)

All machine-run evaluation numbers below come directly from recorded runs in this repository. Human-only metrics are marked as pending so they can be filled honestly after two-person labelling and audit.

---

## 1. Classifier Quality (Synthetic Weak-Label Dataset, `n = 600` ads)

### Local TF-IDF Models (`data/work/model_eval.json`, `n = 150` test split)
| Model | Precision | Recall | F1 | Accuracy | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| XGBoost | 0.9890 | 0.9890 | 0.9890 | 0.9867 | 0.9881 |
| Small FFNN | 1.0000 | 0.9670 | 0.9832 | 0.9800 | 1.0000 |
| **Majority-Vote Ensemble** | **1.0000** | **0.9890** | **0.9945** | **0.9933** | **0.9998** |

### Google Colab T4 GPU (`BAAI/bge-m3` + `DistilBERT`, `n = 120` test split)
| Model | Precision | Recall | F1 | Accuracy | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression (`BGE-M3`) | 0.9467 | 1.0000 | 0.9726 | 0.9667 | 0.9799 |
| XGBoost (`BGE-M3`) | 0.9467 | 1.0000 | 0.9726 | 0.9667 | 0.9940 |
| PyTorch FFNN (`BGE-M3`) | 0.9467 | 1.0000 | 0.9726 | 0.9667 | 0.9839 |
| Multilingual DistilBERT | 0.9589 | 0.9859 | 0.9722 | 0.9667 | 0.9931 |
| **4-Model Majority-Vote Ensemble** | **0.9467** | **1.0000** | **0.9726** | **0.9667** | **0.9897** |

---

## 2. External Real-World English Job Benchmark (`fake_job_postings.csv` / EMSCAD, `n = 17,880`)
80/20 stratified split (`14,304` train / `3,576` held-out test, `866` fraudulent positives overall; selectors masked with `mask_selectors`). Recorded in `data/work/emscad_eval.json`:

| Model | Precision | Recall | F1 | Accuracy | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.5808 | 0.8728 | 0.6975 | 0.9634 | 0.9795 |
| XGBoost | 0.5704 | 0.8902 | 0.6953 | 0.9622 | 0.9839 |
| Small FFNN (class-balanced) | 0.7749 | 0.8555 | **0.8132** | 0.9810 | 0.9748 |
| **3-Model Majority-Vote Ensemble** | **0.6580** | **0.8786** | **0.7525** | **0.9720** | **0.9846** |

---

## 3. Graph Linking Quality & Giant-Blob Guard (`600` synthetic ads vs `ground_truth.csv`)
| Metric | Before Giant-Blob Guard | After Giant-Blob Guard (`threshold = 0.70`) |
|---|---:|---:|
| Connected Component Groups | 174 | 276 |
| Largest-Component Share | **69.67%** (`0.6967`) | **6.50%** (`0.0650`) |
| Pairwise Linking Precision | 0.0898 (`FP = 52,496`) | **1.0000** (`FP = 0`) |
| Pairwise Linking Recall | 0.9094 | 0.7768 |
| Pairwise Linking F1 | 0.1635 | **0.8744** |
| Deleted Records / Edges | 0 | **0** (`240` bridge edges deactivated, preserved) |

---

## 4. Remaining Human-Performed Evaluation Steps (Areeza & Ain)
- **Hand-labelled real test set (`scripts/train_and_eval.py --real-csv` / Colab last cell):** *[Pending human labels in `data/real_labelling.csv`]*
- **Inter-annotator agreement (`scripts/agreement.py`):** *[Pending independent `label_1` & `label_2` → Cohen's $\kappa$]*
- **Precision of flagged ads (human audit sample in Streamlit Investigator Mode):** *[Pending `confirmed / reviewed` count]*
- **Speed & usefulness test (manual case assembly vs JobTrap Trace):** *[Pending timed comparison]*
