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
| Pairwise Linking Precision | 0.0594 (`FP = 82,019`) | **0.9953** (`FP = 21`) |
| Pairwise Linking Recall | 0.9094 | 0.7768 |
| Pairwise Linking F1 | 0.1115 | **0.8726** |
| Deleted Records / Edges | 0 | **0** (`240` bridge edges deactivated, preserved) |

---

## 4. Real Collected Dataset Evaluation (`n = 51` Public Ads; Single-Rater `label_1`, `n = 40` Binary Rows)
Single-rater hand annotation (`label_1` in `data/real_labelling.csv`) tagged all `51` collected Pakistani & regional ads (`23` High Risk `1`, `17` Safe/Low Risk `0`, `11` Uncertain `?`). Binary evaluation excludes the `11` `?` rows (`n = 40`).

### Model & Rule Comparison on Real Ads (`label_1`, `n = 40`)
| Method | Precision | Recall | F1 | Accuracy | ROC-AUC | Confusion (`TP/FP/FN/TN`) |
|---|---:|---:|---:|---:|---:|---:|
| Rule Scorer (`risk_score >= 50`) | 0.5385 | 0.3043 | 0.3889 | 0.4500 | 0.4744 | `7 / 6 / 16 / 11` |
| Rule Scorer (`risk_score >= 35`) | 0.5652 | 0.5652 | 0.5652 | 0.5000 | 0.4744 | `13 / 10 / 10 / 7` |
| Synthetic TF-IDF LogReg (`data/work/model_eval.json`) | 0.5946 | **0.9565** | **0.7333** | **0.6000** | **0.6061** | `22 / 15 / 1 / 2` |
| Synthetic TF-IDF XGBoost | 0.5405 | 0.8696 | 0.6667 | 0.5000 | 0.4974 | `20 / 17 / 3 / 0` |
| Synthetic TF-IDF Small FFNN | 0.5769 | 0.6522 | 0.6122 | 0.5250 | 0.5652 | `15 / 11 / 8 / 6` |
| **Synthetic TF-IDF Ensemble** | **0.5833** | **0.9130** | **0.7119** | **0.5750** | 0.5396 | `21 / 15 / 2 / 2` |
| **EMSCAD + Weak Bundle (`trained_ensemble.pkl`)** | **0.5833** | **0.9130** | **0.7119** | **0.5750** | 0.3926 | `21 / 15 / 2 / 2` |

> **Domain-Shift Observation:** Zero-shot ML classifiers trained on synthetic/weak labels achieve high recall (`0.9130`) on real ads (`21/23` risky ads caught) but over-flag legitimate overseas job postings (`FP = 15`) that share surface keywords (`WhatsApp`, `SAR`, `Saudi Arabia`, `OEP`). Conversely, strict rule thresholding (`risk_score >= 50`) controls false positives (`TN = 11`) while missing subtle multi-channel scams (`FN = 16`).

### Real Collected Graph & Giant-Blob Guard (`n = 51` Ads, `data/real/`)
- **Connected Component Groups:** `39` before -> **`45`** after Giant-Blob Guard (`threshold = 0.70`)
- **Largest-Component Share:** `15.69%` (`0.1569`) before -> **`5.88%`** (`0.0588`) after
- **Edges:** `77` total, **`7`** weak bridge edges deactivated (shared URL shortener hub down-weighted to `0.25`)
- **Exported Case Files:** `5` multi-ad candidate operation packages (`JSON` + `HTML` + `STIX 2.1`)

---

## 5. Human Operation Audit in Investigator Mode (`n = 45` Groups / `51` Ads)
Three reviewers audited 100% of candidate operation groups (`OP-001` through `OP-045`) in Streamlit **Investigator Mode** (`data/real/audit_log.jsonl`, `49` raw log events resolving via `latest_reviews` to `45` unique groups):

- **Reviewer Coverage:** Areeza (`20` groups), Anshara (`19` groups), Haroon (`6` groups) -> **`45 / 45` groups (`100%`)**
- **Overall Group Audit Precision:** **`25 / 45` confirmed (`55.56%`)**, `20 / 45` rejected (`44.44%`), covering **`31 / 51` ads (`60.78%`)**
- **Multi-Ad Linked Operations (`OP-001`–`OP-005`, $\ge 2$ ads, `11` ads):** **`5 / 5` confirmed (`100.00%` precision)** — every cluster produced after Giant-Blob Guard hub filtering was verified as a genuine linked campaign.
- **Unlinked Single-Ad Groups (`OP-006`–`OP-045`, `40` ads):** **`20 / 40` confirmed (`50.00%`)**, `20 / 40` rejected (`50.00%`) — Investigator triage successfully filtered legitimate unlinked listings out from risky singletons.
- **Observed Review Throughput (from audit timestamps):** Reviewing `OP-003` through `OP-045` (`43` consecutive groups, `16:26:38Z`–`16:43:52Z`) completed in ~`17.2` minutes (`~24 s` per group on average).

---

## 6. Speed & Completeness Comparison (Manual vs. JobTrap Trace)
| Method | Time Measured | Completeness & Confidence |
|---|---:|---|
| **Manual Case Assembly (User-Timed Baseline)** | **~19 min** (`~1,140 s`) for 1 case | Incomplete certainty (*"still unsure if we linked all the numbers"*) |
| **JobTrap Trace CLI Pipeline (`build_cases.py`, all 51 ads)** | **`5.5 s`** total (all `5` cases exported to JSON + HTML + STIX 2.1) | Deterministic 100% phone/WhatsApp/email/domain linking across all `51` ads (`~207×` faster than ~19 min manual) |
| **JobTrap Trace UI Review (`audit_log.jsonl`, `OP-003`–`OP-045`)** | **`~24 s`/group** average (`17.2 min` for all `43` consecutive groups) | Interactive selector graph + click-to-download case bundle (`~47×` faster per group vs. ~19 min manual) |

---

## 7. Deferred Human Evaluation Item
- **Inter-annotator agreement (`scripts/agreement.py`):** Deferred — `label_1` (`51/51`) was completed by one rater; `label_2` was omitted, so Cohen's $\kappa$ is not computed rather than fabricated.
