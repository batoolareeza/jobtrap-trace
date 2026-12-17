import csv
from collections import defaultdict
from pathlib import Path

import pytest

from jobtrap.images import hamming
from jobtrap.ocr import available_languages
from jobtrap.pipeline import ingest_folder
from jobtrap.snapshot import verify_manifest
from jobtrap.synth import generate

BEOE = str(Path(__file__).resolve().parents[1] / "data" / "beoe_oep_sample.csv")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("syn")
    info = generate(root / "syn", BEOE, n_ads=160, n_ops=8, seed=3, image_share=0.4)
    data = root / "data"
    records = ingest_folder(info["inbox"], data, BEOE, use_ocr=False)
    gt = {r["file"]: r for r in csv.DictReader(open(root / "syn" / "ground_truth.csv", encoding="utf-8"))}
    return records, gt, data


def test_all_ads_ingested_and_evidence_intact(built):
    records, gt, data = built
    assert len(records) == len(gt) and verify_manifest(data) == []


def test_text_ads_mostly_yield_a_phone(built):
    records, gt, _ = built
    text = [r for r in records if r["kind"] == "text" and gt[r["original_file"]]["scheme_type"]]
    hit = sum(1 for r in text if r["extracted"]["phones"])
    assert hit / len(text) >= 0.95


def test_licensed_agents_are_recognised(built):
    records, gt, _ = built
    legit = [r for r in records if r["kind"] == "text" and gt[r["original_file"]]["op_id"] == ""
             and r["text"].startswith("Sample")]
    assert legit and all(r["beoe"]["status"] == "licensed_active" for r in legit)


def test_reposted_flyers_have_close_phash(built):
    records, gt, _ = built
    by_file = {r["original_file"]: r for r in records}
    pairs = [(f, row["repost_of"]) for f, row in gt.items() if row["repost_of"]]
    assert pairs
    close = sum(hamming(by_file[a]["phash"], by_file[b]["phash"]) <= 10 for a, b in pairs)
    assert close / len(pairs) >= 0.9


def test_different_designs_are_far_apart(built):
    records, gt, _ = built
    by_op = defaultdict(list)
    for r in records:
        if r["phash"] and gt[r["original_file"]]["op_id"] and not int(gt[r["original_file"]]["decoy_design"]):
            by_op[gt[r["original_file"]]["op_id"]].append(r["phash"])
    reps = [v[0] for v in by_op.values()]
    far = [hamming(a, b) > 10 for i, a in enumerate(reps) for b in reps[i + 1:]]
    assert sum(far) / len(far) >= 0.9


@pytest.mark.skipif("eng" not in available_languages(), reason="tesseract not installed")
def test_ocr_reads_a_flyer_phone_number(tmp_path):
    from jobtrap.extractors import extract_all
    from jobtrap.ocr import ocr_image
    from jobtrap.synth import draw_flyer
    draw_flyer(11, "URGENT HIRING for Dubai! Done base visa guaranteed. WhatsApp: 0399 123 4567").save(tmp_path / "f.png")
    out = extract_all(ocr_image(tmp_path / "f.png", "eng"))
    assert "+923991234567" in [p["value"] for p in out["phones"]]
