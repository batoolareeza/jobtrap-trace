"""Usage: python scripts/ingest.py data/inbox --data-dir data [--beoe data/beoe_oep_sample.csv] [--no-ocr]"""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jobtrap.pipeline import ingest_folder  # noqa: E402
from jobtrap.snapshot import verify_manifest  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("input_dir")
ap.add_argument("--data-dir", default="data")
ap.add_argument("--beoe", default="data/beoe_oep_sample.csv")
ap.add_argument("--no-ocr", action="store_true")
a = ap.parse_args()

records = ingest_folder(a.input_dir, a.data_dir, a.beoe, use_ocr=not a.no_ocr)
with_phone = sum(1 for r in records if r["extracted"]["phones"])
print(f"{len(records)} ads ingested, {with_phone} with at least one phone number")
print("licence status:", dict(Counter(r["beoe"]["status"] for r in records if r["beoe"])))
problems = verify_manifest(a.data_dir)
print("evidence check:", "all hashes OK" if not problems else problems)
print(f"records written to {a.data_dir}/records.jsonl")
