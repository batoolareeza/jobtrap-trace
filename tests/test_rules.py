from jobtrap.beoe import BeoeRegistry
from jobtrap.extractors import extract_all
from jobtrap.rules import evaluate_rules, score_record


def _run(text, kind="text", beoe_status="no_licence_claim"):
    extracted = extract_all(text)
    beoe = {"status": beoe_status, "licence_claims": [], "named_oeps": []} if beoe_status else None
    return evaluate_rules(text, extracted=extracted, beoe=beoe, kind=kind)


def _flag_names(res):
    return {f["name"] for f in res["flags"]}


def test_done_base_roman_urdu_and_stretched_letters():
    res = _run("URGENTTT bharti! Koi interview nahi, visaaa lagne ke baad payment. WhatsApp 0399-1234567")
    names = _flag_names(res)
    assert {"urgent", "no_screening", "done_base_visa", "phone_only", "no_company_identity"} <= names
    assert res["score"] >= 70


def test_urdu_script_dunki_flags():
    res = _run("اٹلی جانے کا سفر، گیم گارنٹی، ادائیگی پہنچنے کے بعد ہنڈی سے۔ واٹس ایپ: 0399-1234567")
    assert "dunki_game" in _flag_names(res)
    assert res["score"] >= 40


def test_women_good_looking_flag_requires_both_cues():
    suspicious = _run("Female staff required: receptionist, good looking, age 18-25. WhatsApp 03991234567")
    assert "women_good_looking" in _flag_names(suspicious)

    plain = _run("Receptionist required for Lahore office. 2 years experience, apply hr@company.com.pk")
    assert "women_good_looking" not in _flag_names(plain)


def test_flyer_with_number_flag_only_on_images():
    text = "Hiring driver in Dubai, salary AED 2000. Call 03991234567"
    assert "flyer_with_number" in _flag_names(_run(text, kind="image"))
    assert "flyer_with_number" not in _flag_names(_run(text, kind="text"))


def test_free_email_and_high_salary_without_qualification():
    res = _run("Driver in Qatar, salary QAR 2500. Email ali@gmail.com or call 03991234567")
    names = _flag_names(res)
    assert "free_email" in names
    assert "high_salary_no_qualification" in names
    assert "phone_only" not in names

    # fold() squashes '3000' -> '30', so salary with 3+ trailing zeros must still match
    res2 = _run("24 ghante mein offer letter! Malaysia mein salesman, salary MYR 3000. Registration fee PKR 5000. WhatsApp 03991234567")
    names2 = _flag_names(res2)
    assert "high_salary_no_qualification" in names2
    assert "no_screening" in names2
    assert res2["score"] >= 50


def test_legitimate_oep_ad_scores_zero():
    text = (
        "Sample Margalla Overseas Employment Promoter (Licence No. 1004), Islamabad office. "
        "Vacancies: 5 welder for Portugal. Requirements: 2 years experience, valid passport, "
        "trade test and interview. Service charges as per Emigration Rules. "
        "Apply with CV at hr@company.com.pk or call 051-5556849."
    )
    beoe = {
        "status": "licensed_active",
        "licence_claims": [{"licence_no": "1004", "found": True}],
        "named_oeps": [{"licence_no": "1004", "name": "Sample Margalla Overseas Employment Promoter"}],
    }
    res = evaluate_rules(text, extracted=extract_all(text), beoe=beoe, kind="text")
    assert res["score"] == 0 and res["flags"] == []


def test_beoe_inactive_or_mismatch_adds_signal_and_caps_at_100():
    text = (
        "URGENT HIRING! Done base visa, no interview, no IELTS, salary AED 3000. "
        "WhatsApp 03991234567"
    )
    res = _run(text, kind="image", beoe_status="licence_name_mismatch")
    assert "beoe_licence_name_mismatch" in _flag_names(res)
    assert res["score"] == 100


def test_score_record_matches_pipeline_record_shape():
    record = {
        "kind": "text",
        "text": "24 ghante mein offer letter! Dubai mein driver, salary AED 1500. WhatsApp 03991234567",
        "extracted": extract_all("24 ghante mein offer letter! Dubai mein driver, salary AED 1500. WhatsApp 03991234567"),
        "beoe": {"status": "no_licence_claim"},
    }
    out = score_record(record)
    assert 0 <= out["score"] <= 100
    assert all({"name", "weight", "snippet"} <= f.keys() for f in out["flags"])
    assert out["scam_indicator"]["level"] in {"POSSIBLE_SCAM", "LIKELY_SCAM"}


def test_scam_indicator_flags_free_email_plus_urgency_even_without_visa_terms():
    res = _run("Urgent hiring! Apply immediately. Send CV to recruiter123@gmail.com")
    assert res["scam_indicator"]["level"] in {"POSSIBLE_SCAM", "LIKELY_SCAM"}
    assert "Free Email" in res["scam_indicator"]["reasons"]
    assert "Urgent" in res["scam_indicator"]["reasons"]


def test_documented_indicators_domain_mismatch_sensitive_info_and_cheque_fee():
    scam = _run(
        "Visit https://www.google.com/careers and email hr@google-careers.org. "
        "Send bank details and SSN, deposit check for training equipment."
    )
    names = _flag_names(scam)
    assert {"domain_mismatch", "sensitive_info_request", "cheque_or_equipment_fee"} <= names
    assert scam["scam_indicator"]["level"] == "LIKELY_SCAM"

    # Matching corporate website + corporate email + social link must NOT trigger domain_mismatch
    legit = _run("Apply at https://acme.com.pk or https://facebook.com/acme, email hr@acme.com.pk")
    assert "domain_mismatch" not in _flag_names(legit)
