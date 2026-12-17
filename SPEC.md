# JobTrap Trace: build spec (give this to the coding agent)

Goal: implement the pipeline in the project report, Section 8, as a Python package `jobtrap/`.
Rules for the agent: one module per task, add tests with every module, never remove existing tests,
keep functions small and readable, no network calls except in `collectors/web_page.py`.

## Pipeline
1 Collect + snapshot (SHA-256)  2 OCR + extractors  3 Risk score (rules, then trained model)
4 BEOE licence check  5 Selector graph  6 Giant-blob guard  7 Human review  8 Case file + STIX

## Data contract (one JSON record per ad sighting, data/records.jsonl)
ad_id, sha256, source, original_file, platform, posted_at, collected_at, kind (text|image),
phash, text, text_origin (text|ocr), extracted{phones[], emails[], urls[], ibans[], selectors[]},
beoe{status, licence_claims[], named_oeps[]}, warnings[]
Later days add: risk{score, flags[]}, scheme{type, confidence}, group_id, review{status, reviewer, time}.

## Done on Day 1 (do not rewrite)
normalize.py, extractors.py, snapshot.py, images.py, ocr.py, beoe.py, collectors/, pipeline.py, synth.py

## Day 2: rules + labelling
* `jobtrap/rules.py`: red flags from report Section 3.5 (no company name/address, phone only,
  free email, urgent, high salary with no qualification, "no interview/IELTS/experience",
  done base / reach base, women "good looking" jobs, dunki / game, flyer with number printed).
  Run on `normalize.fold(text)`. Each flag has a name, weight and the matched snippet.
  Score = weighted sum capped at 100. Add licence-status signal from beoe (signal only).
* `jobtrap/schemes.py`: possible scheme type with confidence: done_base_visa, dunki,
  women_jobs, generic_fraud, none.
* `docs/label_guide.md`: one page saying what counts as high risk.
* `scripts/export_for_labelling.py`: CSV with ad_id, text, empty label columns for two labellers.
* `scripts/agreement.py`: Cohen's kappa between two label files.

## Day 3: model
* Weak label = risky if (selector reused across 3+ unrelated sources OR licence inactive/unknown)
  AND 2+ red flags. Hide phone, wallet, IBAN, email from text before training.
* Embeddings: BAAI/bge-m3 (run on Colab). Classifiers: LogisticRegression, XGBoost, small FFNN,
  DistilBERT (multilingual). Majority vote ensemble.
* Evaluate on the hand-labelled REAL set: precision, recall, F1, ROC-AUC. Also report on synthetic separately.

## Day 4: graph + app
* `graph.py`: nodes = ads and selectors (phone, wallet, iban, email, domain) and pHash buckets
  (hamming <= 10). Every edge stores a reason string. Components = candidate operations.
* `blob_guard.py`: score each link with text similarity, cut links under a threshold (start 0.7),
  never delete data. Report largest-component share before and after. Down-weight selectors that
  appear in too many unrelated groups (aggregator numbers, stock flyers).
* `app.py` (Streamlit): summary table, group detail, blurred images by default, confirm/reject
  buttons, audit log (reviewer, action, time). Nothing is "confirmed" without a human.
* `case_file.py`: HTML + JSON case file, `stix2` export.

## Evaluation (report 8.3)
Classifier quality, precision of flagged ads on a reviewed sample, label agreement (kappa),
linking quality vs `operations.json` on synthetic data, largest-group share before/after the guard.
