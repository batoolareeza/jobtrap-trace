# Prompts for Antigravity (copy one at a time, review the diff, run pytest, commit)

## 0. Orientation (do this first)
Read README.md and SPEC.md. Run `python -m pytest -q` and tell me if anything fails.
Do not change code yet. Summarise each module in jobtrap/ in one line.

## 1. Real flyers (after you collect some)
I put real public flyer screenshots in data/inbox. Run scripts/ingest.py on them with OCR.
For every flyer where OCR missed a phone number I can see in the image, show me the OCR text
and suggest preprocessing changes in jobtrap/ocr.py (threshold, sharpen, crop). Add a test
using one anonymised sample. Do not remove existing tests.

## 2. Extractor hardening
Here are ad texts where extraction failed: <paste>. Add them as test cases in
tests/test_extractors.py first, watch them fail, then fix jobtrap/extractors.py minimally.

## 3. Day 2 kickoff
Following SPEC.md "Day 2", implement jobtrap/rules.py only, with tests in tests/test_rules.py.
Use normalize.fold on the text. Each flag returns name, weight and matched snippet.
Include Roman Urdu variants. Do not touch other modules.
