from jobtrap.extractors import (extract_all, extract_phones, iban_checksum_ok, make_pk_iban,
                                normalize_pk_number)

SAME = "+92399" + "1234567"


def phones(text):
    return [p["value"] for p in extract_phones(text)]


def test_phone_formats_all_normalise_the_same():
    for raw in ["03991234567", "0399-1234567", "0399 123 4567", "+92 399 1234567",
                "+92-399-123-4567", "0092 399 1234567", "923991234567"]:
        assert phones(f"call {raw} now") == [SAME], raw


def test_urdu_digits_are_read():
    assert extract_all("رابطہ ۰۳۹۹۱۲۳۴۵۶۷")["phones"][0]["value"] == SAME


def test_landline():
    p = extract_all("office 051-5556849")["phones"][0]
    assert p["kind"] == "landline" and p["value"] == "+925155 56849".replace(" ", "")


def test_no_false_positives():
    assert phones("Salary PKR 150000 in 2026, 45 vacancies, ref 12345678") == []


def test_whatsapp_and_wallet_tags_stay_on_the_right_number():
    out = extract_phones("WhatsApp: 0399 111 2222 | Pay via EasyPaisa 0399 333 4444")
    a, b = out
    assert a["whatsapp"] and not a["wallet"]
    assert b["wallet"] == "easypaisa" and not b["whatsapp"]


def test_wa_me_link_counts_as_whatsapp():
    p = extract_phones("chat wa.me/923991234567")[0]
    assert p["value"] == SAME and p["whatsapp"]


def test_iban_checksum_and_phone_not_taken_from_iban():
    iban = make_pk_iban("SCBL", "0000001123456702")
    assert iban_checksum_ok(iban) and not iban_checksum_ok(iban[:-1] + "0")
    spaced = " ".join([iban[:4], iban[4:8], iban[8:12], iban[12:16], iban[16:20], iban[20:]])
    out = extract_all(f"Bank {spaced}")
    assert out["ibans"][0]["value"] == iban and out["ibans"][0]["checksum_ok"]
    assert out["phones"] == []


def test_email_free_provider_and_obfuscation():
    out = extract_all("mail me: ali (at) gmail dot com or hr@company.com.pk")
    flags = {e["value"]: e["free_provider"] for e in out["emails"]}
    assert flags == {"ali@gmail.com": True, "hr@company.com.pk": False}


def test_urls_and_selectors():
    out = extract_all("join t.me/jobsgulf or www.example.com/apply, call 03991234567")
    assert {u["domain"] for u in out["urls"]} == {"t.me", "example.com"}
    assert f"phone:{SAME}" in out["selectors"] and "domain:t.me" in out["selectors"]


def test_normalize_number_helper():
    assert normalize_pk_number("0399-1234567") == SAME


def test_urdu_label_between_two_numbers_belongs_to_the_second():
    a, b = extract_phones("واٹس ایپ: 0399-6330434 جاز کیش 0399 954 8620")
    assert a["whatsapp"] and a["wallet"] is None
    assert b["wallet"] == "jazzcash" and not b["whatsapp"]


def test_trailing_label_after_last_number_still_works():
    p = extract_phones("call 03991234567 (WhatsApp)")[0]
    assert p["whatsapp"]


def test_real_olx_obfuscated_phone_numbers():
    # Real OLX ads swap 0 -> O and insert slashes or commas to evade filters
    a = extract_all("Whatsapp : O3O3 / 5O2 / 45 / 77")
    assert a["phones"] and a["phones"][0]["value"] == "+923035024577"
    assert a["phones"][0]["whatsapp"]

    b = extract_all("WHATSAPP: +92 - 3O6 - 63, OO, 975")
    assert b["phones"] and b["phones"][0]["value"] == "+923066300975"
    assert b["phones"][0]["whatsapp"]

    c = extract_all("WhatsApp: +92 - 3O7 - 65, 39, 5O3")
    assert c["phones"] and c["phones"][0]["value"] == "+923076539503"
    assert c["phones"][0]["whatsapp"]
