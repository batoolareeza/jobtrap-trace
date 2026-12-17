# JobTrap Trace

Finding fake overseas-job and illegal-migration agent operations in Pakistan.
Air University, NCSA. Semester project, Fall 2026. Areeza Batool (242367) and Ain Anshara (242303).

The tool reads public ads (text and flyer images), pulls out link clues (phone, WhatsApp,
wallet, IBAN, email, URL, image fingerprint), checks the agent against the BEOE licence list,
and builds case files for a human investigator. It outputs **risk, never a verdict**.

## Status

| Day | Done |
|---|---|
| 1 | Collectors, evidence snapshots (SHA-256), OCR, extractors, BEOE check, synthetic data, tests |
| 2 | Red-flag rules, scheme type, label guide, hand labelling |
| 3 | Weak labels, embeddings, 4 models + ensemble, evaluation |
| 4 | Selector graph, giant-blob guard, Streamlit review UI, audit log, case file + STIX |

## Setup

```bash
git clone <your repo url> && cd jobtrap-trace
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# OCR needs the Tesseract program too:
#   Ubuntu/Codespaces: sudo apt install tesseract-ocr tesseract-ocr-urd
#   Windows: install from the UB Mannheim build and tick Urdu, then add it to PATH
python -m pytest -q
```

## Run

```bash
python scripts/generate_synthetic.py --out data/synthetic --n-ads 600   # fake test data
python scripts/ingest.py data/synthetic/inbox --data-dir data/work      # snapshot, OCR, extract, licence check
```

Real data: save public flyers or copied ad text into `data/inbox/` (optional
`<file>.meta.json` with `source_url`, `platform`, `posted_at`), then ingest that folder.

## Data and ethics

* Public pages only, saved by hand. No fake accounts, no contact with suspects.
* We do not extract CNIC numbers or other personal identity data.
* Synthetic data is labelled synthetic (numbers use the 0399 prefix). Never report it as real results.
* `data/beoe_oep_sample.csv` is a **fake sample**. Replace it with the real BEOE OEP list
  (columns: `licence_no,name,status,city`).
* Raw collected data is git-ignored on purpose. Do not push suspect or victim data.
* Get instructor approval for every real data source before collecting.
