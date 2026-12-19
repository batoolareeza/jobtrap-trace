from jobtrap.extractors import extract_all
from jobtrap.weak_labels import assign_weak_labels, mask_selectors, selector_source_counts


def test_mask_selectors_hides_phone_wallet_iban_email_url():
    text = (
        "Urgent Dubai job! WhatsApp: 0399-1234567, JazzCash 0399 954 8620, "
        "IBAN PK36SCBL0000001123456702, mail hr (at) gmail dot com or https://example.com/apply"
    )
    masked = mask_selectors(text)
    assert "0399" not in masked
    assert "1234567" not in masked
    assert "PK36SCBL" not in masked
    assert "gmail.com" not in masked
    assert "example.com" not in masked
    assert "<PHONE>" in masked and "<IBAN>" in masked and "<EMAIL>" in masked and "<URL>" in masked


def test_weak_label_requires_reused_or_bad_licence_and_two_flags():
    shared_text = "Urgent hiring Dubai! No interview, no IELTS. WhatsApp 0399-1112222"
    ext = extract_all(shared_text)
    recs = [
        {"ad_id": f"a{i}", "sha256": f"sha{i}", "source": f"src://{i}",
         "text": shared_text, "extracted": ext, "beoe": {"status": "no_licence_claim"}}
        for i in range(3)
    ]
    # Add a bad-licence single record with >=2 flags -> still risky
    recs.append({
        "ad_id": "badlic", "sha256": "shabad", "source": "src://bad",
        "text": "Urgent hiring Dubai! No interview. Call 0399-9998888",
        "extracted": extract_all("Urgent hiring Dubai! No interview. Call 0399-9998888"),
        "beoe": {"status": "licence_inactive"},
    })
    # Add a legit licensed ad -> 0
    legit_text = "Sample Orion OEP (Licence No. 1001), Rawalpindi office. 3 years experience, interview. hr@orion.com.pk 051-5551234"
    recs.append({
        "ad_id": "legit", "sha256": "shalegit", "source": "src://legit",
        "text": legit_text, "extracted": extract_all(legit_text),
        "beoe": {"status": "licensed_active", "named_oeps": [{"licence_no": "1001"}]},
    })

    counts = selector_source_counts(recs)
    assert counts["phone:+923991112222"] == 3

    labeled = {r["ad_id"]: r for r in assign_weak_labels(recs)}
    assert labeled["a0"]["weak_label"] == 1
    assert labeled["badlic"]["weak_label"] == 1
    assert labeled["legit"]["weak_label"] == 0
