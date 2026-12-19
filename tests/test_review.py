import pytest
from PIL import Image

from jobtrap.review import append_audit_entry, build_summary_rows, latest_reviews, load_audit_log, render_image_bytes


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
