import json

from jobtrap.case_file import build_case_data, export_case_html, export_case_json, export_case_stix
from jobtrap.extractors import extract_all
from jobtrap.graph import build_graph, connected_components
from jobtrap.rules import score_record
from jobtrap.schemes import classify_record


def test_case_file_exports_json_html_and_valid_stix(tmp_path):
    t1 = "Urgent Dubai driver! Done base visa, email scam@gmail.com, join t.me/fakejob"
    r1 = {
        "ad_id": "ad1", "sha256": "abc123", "source": "file://1", "platform": "telegram_channel",
        "posted_at": "2026-12-01T10:00", "kind": "text", "phash": None, "text": t1,
        "extracted": extract_all(t1), "beoe": {"status": "no_licence_claim"},
    }
    r1["risk"] = score_record(r1)
    r1["scheme"] = classify_record(r1)

    g = build_graph([r1])
    comps = connected_components(g)
    case = build_case_data(comps[0], {"ad1": r1}, review={"status": "confirmed", "reviewer": "Areeza"})

    json_txt = export_case_json(case, tmp_path / "case.json")
    assert json.loads(json_txt)["group_id"] == "OP-001"

    html_txt = export_case_html(case, tmp_path / "case.html")
    assert "never a legal verdict" in html_txt and "OP-001" in html_txt

    stix_txt = export_case_stix(case, tmp_path / "case.stix.json")
    bundle = json.loads(stix_txt)
    assert bundle["type"] == "bundle"
    assert any(o["type"] == "report" for o in bundle["objects"])
    assert any(o["type"] == "indicator" for o in bundle["objects"])

    pub_case = build_case_data(comps[0], {"ad1": r1}, review=None)
    pub_stix = export_case_stix(pub_case)
    assert "unreviewed" not in pub_stix
