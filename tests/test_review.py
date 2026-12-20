from pathlib import Path

import pytest
from PIL import Image

from jobtrap.review import (
    analyze_ad_text,
    append_audit_entry,
    append_record_jsonl,
    build_summary_rows,
    html_to_text,
    latest_reviews,
    load_audit_log,
    public_summary_rows,
    render_image_bytes,
)


from jobtrap.ui_theme import (
    CUSTOM_CSS,
    EXPLODED_PIPELINE_HTML,
    HERO_SHOWCASE_HTML,
    SPARKLE_CURSOR_SCRIPT,
    feature_cards_html,
    render_clue_pills_html,
    render_highlighted_text_html,
    render_operation_graph_html,
    render_risk_gauge_svg,
    render_scam_indicator_html,
    render_signal_bars_html,
)


def test_ui_theme_renders_jobtrap_cards_and_sparkle_cursor():
    cards = feature_cards_html()
    assert "jt-card" in cards and "BEOE Licence Check" in cards and "data-tab=" in cards
    assert "TRACE" in HERO_SHOWCASE_HTML and "Nature" not in HERO_SHOWCASE_HTML
    assert "baDivider" in HERO_SHOWCASE_HTML and "baBefore" in HERO_SHOWCASE_HTML
    assert "1. Artificial Urgency" in EXPLODED_PIPELINE_HTML and ".py" not in EXPLODED_PIPELINE_HTML
    assert "max-width: 768px" in CUSTOM_CSS and "max-width: 680px" in HERO_SHOWCASE_HTML
    assert "jt-sparkle-canvas" in SPARKLE_CURSOR_SCRIPT and "ctx.arc(" not in SPARKLE_CURSOR_SCRIPT
    assert "jt-workbench-banner" in CUSTOM_CSS

    scam_card = render_scam_indicator_html({"level": "POSSIBLE_SCAM", "label": "Possible Scam", "reasons": ["Free Email", "Urgent"]})
    assert "Possible Scam" in scam_card and "Free Email" in scam_card

    gauge = render_risk_gauge_svg(75, "done_base_visa", 0.85)
    assert "HIGH RISK INDICATORS" in gauge and "done_base_visa" in gauge
    bars = render_signal_bars_html([{"name": "done_base_visa", "weight": 30, "snippet": "done base"}])
    assert "Done Base Visa" in bars
    pills = render_clue_pills_html(["phone:+923991234567", "whatsapp:+923991234567"])
    assert "jt-clue-phone" in pills and "jt-clue-whatsapp" in pills
    hi = render_highlighted_text_html("Done base visa urgent", [{"name": "done_base_visa", "snippet": "Done base"}])
    assert "jt-mark-flag" in hi
    graph_html = render_operation_graph_html({
        "ad_ids": ["a1"], "selectors": ["phone:+923991234567"],
        "edges": [{"ad_node": "ad:a1", "target_node": "phone:+923991234567", "kind": "phone", "reason": "shared"}],
    })
    assert "phone:+923991234567" in graph_html


def test_analyze_ad_text_and_append_record(tmp_path):
    beoe = Path(__file__).resolve().parents[1] / "data" / "beoe_oep_sample.csv"
    rec = analyze_ad_text(
        "Urgent Dubai driver! Done base visa, no interview. WhatsApp 0399-1234567",
        beoe_csv=beoe,
    )
    assert rec["risk"]["score"] >= 50
    assert rec["scheme"]["type"] == "done_base_visa"
    assert "phone:+923991234567" in rec["extracted"]["selectors"]

    rpath = tmp_path / "records.jsonl"
    append_record_jsonl(rpath, rec)
    append_record_jsonl(rpath, rec)  # deduped by ad_id
    assert len(rpath.read_text(encoding="utf-8").splitlines()) == 1
    assert "hello" in html_to_text("<html><script>x=1</script><body><p>hello</p></body></html>")


def test_audit_log_requires_reviewer_and_tracks_latest_decision(tmp_path):
    log_path = tmp_path / "audit_log.jsonl"
    with pytest.raises(ValueError):
        append_audit_entry(log_path, "OP-001", "", "confirm")

    append_audit_entry(log_path, "OP-001", "Areeza", "confirm", "Shared wallet + done base")
    append_audit_entry(log_path, "OP-002", "Ain", "reject", "Legit OEP")
    entries = load_audit_log(log_path)
    assert len(entries) == 2

    rev = latest_reviews(entries)
    assert rev["OP-001"]["status"] == "confirmed"
    assert rev["OP-001"]["reviewer"] == "Areeza"
    assert rev["OP-002"]["status"] == "rejected"

    rows = build_summary_rows(
        [{"group_id": "OP-001", "ad_ids": ["a1"], "selectors": ["phone:+923991234567"], "size": 1}],
        {"a1": {"risk": {"score": 80}, "scheme": {"type": "done_base_visa"}}},
        rev,
    )
    assert rows[0]["review_status"] == "confirmed" and rows[0]["max_risk"] == 80

    pub = public_summary_rows(
        [{"group_id": "OP-001", "ad_ids": ["a1"], "selectors": ["phone:+923991234567"], "size": 1}],
        {"a1": {"risk": {"score": 80}, "scheme": {"type": "done_base_visa"}}},
    )
    assert "review_status" not in pub[0] and "reviewer" not in pub[0] and pub[0]["max_risk"] == 80


def test_render_image_bytes_blurs_by_default(tmp_path):
    img_path = tmp_path / "flyer.png"
    img = Image.new("RGB", (100, 100), (255, 255, 255))
    for x in range(40, 60):
        for y in range(40, 60):
            img.putpixel((x, y), (0, 0, 0))
    img.save(img_path)

    blurred = render_image_bytes(img_path, blurred=True)
    clear = render_image_bytes(img_path, blurred=False)
    assert blurred != clear


def test_security_ssrf_and_investigator_access():
    from jobtrap.security import validate_public_url, verify_investigator_access

    assert validate_public_url("https://example.com/jobs/1") == "https://example.com/jobs/1"
    for bad in (
        "file:///etc/passwd",
        "http://localhost:8501",
        "http://127.0.0.1/internal",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/secret",
        "https://user:pass@example.com/",
    ):
        with pytest.raises(ValueError):
            validate_public_url(bad)

    ok_remote, _ = verify_investigator_access("", None, {"host": "jobtrap.streamlit.app"})
    assert not ok_remote
    ok_bad_key, _ = verify_investigator_access("wrong", "s3cr3t", {"host": "jobtrap.streamlit.app"})
    assert not ok_bad_key
    ok_good_key, _ = verify_investigator_access("s3cr3t", "s3cr3t", {"host": "jobtrap.streamlit.app"})
    assert ok_good_key
    ok_local, _ = verify_investigator_access("", None, {"host": "localhost:8501"})
    assert ok_local


def test_hero_claims_and_app_text_match_engine():
    from streamlit.testing.v1 import AppTest

    beoe = Path(__file__).resolve().parents[1] / "data" / "beoe_oep_sample.csv"
    hero_ad = "URGENTTT Dubai! Done base visaaa, no interview. Whatsapp: O3O3 / 5O2 / 45 / 77"
    res = analyze_ad_text(hero_ad, beoe_csv=beoe)
    assert "phone:+923035024577" in res["extracted"]["selectors"]
    assert f"Risk {res['risk']['score']} / 100" in HERO_SHOWCASE_HTML
    conf_pct = int(round(res["scheme"]["confidence"] * 100))
    assert f"{res['scheme']['type']} ({conf_pct}%)" in HERO_SHOWCASE_HTML
    assert "69.7% &rarr; 6.5%" in HERO_SHOWCASE_HTML and "99.5%" in HERO_SHOWCASE_HTML

    app_py = Path(__file__).resolve().parents[1] / "app.py"
    src = app_py.read_text(encoding="utf-8")
    assert "Download STIX 2.1" in src
    assert "Download Case JSON" not in src and "Download Case HTML" not in src

    at = AppTest.from_file(str(app_py), default_timeout=25).run()
    assert not at.exception
    assert not any("Dataset path" in (t.label or "") or "BEOE registry path" in (t.label or "") for t in at.text_input)
