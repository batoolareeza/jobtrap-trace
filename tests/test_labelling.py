import csv
import json

from scripts.agreement import cohens_kappa, compare_two_columns, compare_two_files
from scripts.export_for_labelling import export_csv


def test_export_for_labelling_creates_two_labeller_columns(tmp_path):
    records = [
        {"ad_id": "a1", "platform": "facebook_group", "kind": "text", "text": "Ad 1",
         "beoe": {"status": "no_licence_claim"}, "risk": {"score": 70}, "scheme": {"type": "dunki"}},
        {"ad_id": "a2", "platform": "tiktok_caption", "kind": "image", "text": "Ad 2",
         "beoe": {"status": "licensed_active"}, "risk": {"score": 0}, "scheme": {"type": "none"}},
    ]
    out = tmp_path / "batch.csv"
    n = export_csv(records, out, n=10)
    assert n == 2
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert len(rows) == 2
    assert rows[0]["ad_id"] == "a1"
    assert rows[0]["label_1"] == "" and rows[0]["label_2"] == ""
    assert rows[0]["scheme_1"] == "" and rows[0]["scheme_2"] == ""


def test_cohens_kappa_known_values_and_file_comparison(tmp_path):
    res = cohens_kappa(["1", "1", "0", "0"], ["1", "1", "0", "0"])
    assert res["kappa"] == 1.0 and res["observed_agreement"] == 1.0

    # Balanced 2x2 (N=20): 16 agree (8+8), 4 disagree (2+2) -> p_o=0.80, p_e=0.50, kappa=0.60
    a = ["1"] * 10 + ["0"] * 10
    b = ["1"] * 8 + ["0"] * 2 + ["1"] * 2 + ["0"] * 8
    res2 = cohens_kappa(a, b)
    assert res2["kappa"] == 0.6

    f1 = tmp_path / "a.csv"
    f2 = tmp_path / "b.csv"
    f1.write_text("ad_id,label\nx1,1\nx2,0\nx3,1\n", encoding="utf-8")
    f2.write_text("ad_id,label\nx1,1\nx2,0\nx3,0\n", encoding="utf-8")
    cmp_files = compare_two_files(f1, f2)
    assert cmp_files["n"] == 3 and cmp_files["agree"] == 2
    assert len(cmp_files["disagreements"]) == 1 and cmp_files["disagreements"][0]["ad_id"] == "x3"

    shared = tmp_path / "shared.csv"
    shared.write_text("ad_id,label_1,label_2\nx1,1,1\nx2,0,0\nx3,1,0\n", encoding="utf-8")
    cmp_cols = compare_two_columns(shared)
    assert cmp_cols["kappa"] == cmp_files["kappa"]
