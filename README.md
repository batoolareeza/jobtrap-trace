# JobTrap Trace

Finding fake overseas-job and illegal-migration agent operations in Pakistan.
Air University, NCSA. Semester project, Fall 2026. Areeza Batool (242367) and Ain Anshara (242303).

The tool reads public ads (text and flyer images), pulls out link clues (phone, WhatsApp,
wallet, IBAN, email, URL, image fingerprint), checks the agent against the BEOE licence list,
scores risk flags and possible scheme type, links ads into candidate operations with a giant-blob
guard, and builds case files + STIX 2.1 bundles for human review. It outputs **risk, never a verdict**.

## Status

| Day | Done |
|---|---|
| 1 | Collectors, evidence snapshots (SHA-256), OCR, extractors, BEOE check, synthetic data, tests |
| 2 | Red-flag rules, scheme type, label guide, two-labeller CSV export & Cohen's kappa |
| 3 | Weak labels, selector masking, LR + XGBoost + FFNN + DistilBERT Colab script, evaluation |
| 4 | Selector graph, giant-blob guard, Streamlit review UI, audit log, HTML/JSON/STIX case files |

## Setup

```bash
git clone https://github.com/batoolareeza/jobtrap-trace.git && cd jobtrap-trace
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# OCR needs the Tesseract program too:
#   Ubuntu/Codespaces: sudo apt install tesseract-ocr tesseract-ocr-urd
#   Windows: install from the UB Mannheim build and tick Urdu, then add it to PATH
python -m pytest -q
```

- **Open in GitHub Desktop:** [Open Repository in GitHub Desktop](x-github-client://openRepo/https://github.com/batoolareeza/jobtrap-trace)
- **Launch Desktop UI (Windows):** Double-click `launch_desktop.bat` (or run `.venv\Scripts\python.exe -m streamlit run app.py`).
- **Deploy Web App:** Connect `batoolareeza/jobtrap-trace` (`main`, `app.py`) on [Streamlit Community Cloud](https://share.streamlit.io/) — `packages.txt` and `requirements.txt` are already included.
- **Train on Colab GPU (`BAAI/bge-m3` + DistilBERT):** [Open Colab Notebook](https://colab.research.google.com/github/batoolareeza/jobtrap-trace/blob/main/notebooks/colab_train_bge_m3.ipynb)

## Run

```bash
python scripts/generate_synthetic.py --out data/synthetic --n-ads 600   # fake test data
python scripts/ingest.py data/synthetic/inbox --data-dir data/work      # snapshot, OCR, extract, licence check
python scripts/score_records.py --records data/work/records.jsonl       # red-flag risk + scheme type
python scripts/train_and_eval.py --records data/work/records.jsonl --gt data/synthetic/ground_truth.csv
python scripts/build_cases.py --records data/work/records.jsonl --gt data/synthetic/ground_truth.csv --out-dir data/work/cases
streamlit run app.py                                                    # human investigator review UI
```

Real data: save public flyers or copied ad text into `data/inbox/` (optional
`<file>.meta.json` with `source_url`, `platform`, `posted_at`), then ingest that folder into `data/real`,
export for two-person labelling with `scripts/export_for_labelling.py`, and compute Cohen's kappa with `scripts/agreement.py`.
For Colab GPU training (`BAAI/bge-m3` + `distilbert-base-multilingual-cased`), upload `data/work/weak_dataset.csv` and run `scripts/colab_train_bge_m3.py`.

## Data and ethics

* Public pages only, saved by hand. No fake accounts, no contact with suspects.
* We do not extract CNIC numbers or other personal identity data.
* Synthetic data is labelled synthetic (numbers use the 0399 prefix). Never report it as real results.
* `data/beoe_oep_sample.csv` is a **fake sample**. Replace it with the real BEOE OEP list
  (columns: `licence_no,name,status,city`).
* Raw collected data (`data/inbox/`, `data/raw/`, `data/real/`) is git-ignored on purpose. Do not push suspect or victim data.
* Get instructor approval for every real data source before collecting.
