from jobtrap.schemes import SCHEME_TYPES, classify_record, classify_scheme


def test_done_base_visa_scheme():
    out = classify_scheme("Urgent hiring Dubai. Done base visa guaranteed, pay after visa. WhatsApp 03991234567")
    assert out["type"] == "done_base_visa"
    assert 0.6 <= out["confidence"] <= 0.95
    assert out["evidence"]


def test_dunki_scheme_in_urdu():
    out = classify_scheme("اٹلی جانے کا سفر، گیم گارنٹی، ادائیگی پہنچنے کے بعد ہنڈی سے۔")
    assert out["type"] == "dunki"
    assert 0.6 <= out["confidence"] <= 0.95


def test_women_jobs_scheme_requires_risky_combination():
    risky = classify_scheme("Dubai mein ladies staff chahiye: receptionist. Good looking, umar 18-25.")
    assert risky["type"] == "women_jobs"
    assert risky["confidence"] >= 0.6

    plain = classify_scheme("Receptionist needed in Lahore office. 2 years experience.")
    assert plain["type"] == "none"


def test_generic_fraud_from_cues_or_high_risk():
    by_cue = classify_scheme("24 ghante mein offer letter! Sirf PKR 15000 registration fee. JazzCash 03991234567")
    assert by_cue["type"] == "generic_fraud"
    assert by_cue["confidence"] >= 0.55

    by_risk = classify_scheme("Urgent hiring abroad! Contact 03991234567", risk={"score": 55, "flags": []})
    assert by_risk["type"] == "generic_fraud"


def test_legit_ad_is_none_and_all_types_valid():
    legit = classify_scheme(
        "Sample Orion OEP (Licence No. 1001). 5 years experience, trade test and interview.",
        risk={"score": 0, "flags": []},
    )
    assert legit["type"] == "none"
    assert legit["type"] in SCHEME_TYPES


def test_classify_record_wrapper():
    rec = {"text": "Done base visa for Romania!", "risk": {"score": 50, "flags": []}}
    out = classify_record(rec)
    assert out["type"] == "done_base_visa"
