"""Rule-based red-flag scoring (Day 2, report Section 3.5).

Rules run on ``normalize.fold(text)`` so stretched letters and mixed case are
matched uniformly across English, Roman Urdu, and Urdu script. Each matched flag
records a name, weight, and matched snippet; the total score is capped at 100.
"""
import re
from typing import Any

from .normalize import fold

# Patterns run on folded text (lowercased, stretched letters squashed).
_URGENT_RE = re.compile(
    r"\b(?:urgent(?:ly)?|urgent\s+departure|immediate\s+departure|limited\s+seats?|"
    r"seats?\s+(?:kam|limited)\s*(?:hain)?|fori|fawri|within\s+24\s*h(?:ours?|rs)?|"
    r"24\s*ghant[ae]y?\s*(?:mein|me)|aaj\s+hi|jaldi\s+rabta)\b|"
    r"(?:فوری|فوری\s+بھرتی|محدود\s+نشستیں|24\s*گھنٹے)",
    re.I,
)

_DONE_BASE_RE = re.compile(
    r"\b(?:done\s*base|reach\s*base|guaranteed?\s+visa|visa\s+guarante[ed]?|"
    r"100%\s*visa|pay\s+after\s+visa|visa\s+lagne\s+ke\s+baad(?:\s+payment)?|"
    r"confirm\s+visa)\b|"
    r"(?:ڈن\s*بیس|ریچ\s*بیس|ویز[ہ|ا]\s*گارنٹی|پکا\s*ویز[ہ|ا])",
    re.I,
)

_NO_SCREENING_RE = re.compile(
    r"\b(?:no\s+interview|without\s+interview|no\s+ielts|without\s+ielts|"
    r"no\s+experience(?:\s+needed|\s+required)?|no\s+qualification|no\s+degree|"
    r"no\s+test|bina\s+(?:interview|ielts|tajurba|experience)|"
    r"koi\s+interview\s+nahi|ielts\s+nahi|experience\s+zaroori\s+nahi|"
    r"medical\s+(?:baad|arranged)|offer\s+letter\s+within\s+24|"
    r"24\s*ghant[ae]y?\s*(?:mein|me)\s*offer\s+letter|"
    r"registration\s+fee|processing\s+fee|advance\s+fee)\b|"
    r"(?:کوئی\s+انٹرویو\s+نہیں|آئیلٹس\s+نہیں|تجربہ\s+ضروری\s+نہیں|بغیر\s+انٹرویو|"
    r"24\s*گھنٹے\s*میں\s*آفر\s*لیٹر|رجسٹریشن\s*فیس)",
    re.I,
)

_DUNKI_RE = re.compile(
    r"\b(?:dunki|donkey\s+route|the\s+game|game\s+lagway?en?|game\s+guaranteed?|"
    r"illegal\s+(?:entry|border|route)|europe\s+travel\s+service|"
    r"hundi|hawala|after\s+arrival|pohanchne\s+ke\s+baad)\b|"
    r"(?:ڈنکی|گیم\s*گارنٹی|گیم|ہنڈی|حوالہ|پہنچنے\s+کے\s+بعد)",
    re.I,
)

_WOMEN_ROLE_RE = re.compile(
    r"\b(?:female\s+staff|ladies\s+staff|girls?\s+(?:needed|required)|"
    r"receptionist|secretary|beautician|cabin\s+crew|air\s*hostess)\b|"
    r"(?:خواتین\s*اسٹاف|لڑکیاں\s*درکار|ریسیپشنسٹ|بیوٹیشن|کیبن\s*کریو)",
    re.I,
)

_WOMEN_APPEARANCE_RE = re.compile(
    r"\b(?:good\s*looking|smart\s+(?:girls?|female)|attractive|young\s+(?:girls?|female)|"
    r"age\s*1[89]\s*[-–to]+\s*2[0-6]|umar\s*1[89]\s*[-–to]+\s*2[0-6])\b|"
    r"(?:خوبصورت|جوان|عمر\s*1[89]\s*(?:سے|تا)\s*2[0-6])",
    re.I,
)

_SALARY_RE = re.compile(
    r"(?:\b(?:pkr|rs\.?|aed|sar|qar|eur|omr|myr|usd|\$|€)\s*[\d,]{2,}|"
    r"\b(?:high\s+salary|attractive\s+salary|handsome\s+salary|tankhwah)\b|"
    r"تنخواہ)",
    re.I,
)

_QUALIFICATION_RE = re.compile(
    r"\b(?:\d+\s*\+?\s*years?\s+experience|experience\s+(?:preferred|required)|"
    r"degree|diploma|matric|fsc|bachelor|master|trade\s+test|skill\s+test|"
    r"valid\s+passport|cv|resume)\b|"
    r"(?:تجربہ\s+لازمی|ڈگری|ڈپلومہ|پاسپورٹ)",
    re.I,
)

_COMPANY_IDENTITY_RE = re.compile(
    r"\b(?:pvt\.?\s*ltd\.?|private\s+limited|limited|ltd\.?|llc|inc\.?|corp\.?|"
    r"manpower|overseas\s+employment|enterprises|consulting|solutions|"
    r"hr\s+department|office\s*(?:no\.?|#|:)|address|head\s+office|"
    r"branch|road|street|plaza|tower|floor|emigration\s+rules)\b|"
    r"(?:پرائیویٹ\s+لمیٹڈ|آفس|پتہ)",
    re.I,
)

_UPFRONT_WALLET_RE = re.compile(
    r"\b(?:easypaisa|easy\s*paisa|jazzcash|jazz\s*cash|sadapay|nayapay|"
    r"registration\s+fee|processing\s+fee|advance\s+fee|file\s+charges?|medical\s+fee)\b|"
    r"(?:ایزی\s*پیسہ|جاز\s*کیش|رجسٹریشن\s*فیس)",
    re.I,
)

_SENSITIVE_INFO_RE = re.compile(
    r"\b(?:send\s+(?:your\s+)?(?:cnic|ssn|bank\s+(?:account|details|info))|"
    r"social\s+security\s+number|ssn|bank\s+(?:account\s+number|routing|details)|"
    r"atm\s+pin|credit\s+card\s+details|cnic\s+(?:front|back|copy|number))\b|"
    r"(?:شناختی\s+کارڈ|بینک\s+اکاؤنٹ)",
    re.I,
)

_CHEQUE_EQUIPMENT_RE = re.compile(
    r"\b(?:deposit\s+(?:a\s+)?che(?:ck|que)s?|print\s+and\s+deposit|"
    r"training\s+equipment|equipment\s+fee|activation\s+fee|starter\s+kit\s+fee|"
    r"wire\s+transfer)\b",
    re.I,
)

_SOCIAL_OR_SHORT_DOMAINS = {
    "wa.me", "t.me", "bit.ly", "linktr.ee", "facebook.com", "fb.com", "fb.me",
    "tiktok.com", "instagram.com", "youtube.com", "linkedin.com",
}

_BEOE_SIGNAL_WEIGHTS = {
    "licence_inactive": 25,
    "licence_claimed_not_in_list": 25,
    "licence_name_mismatch": 30,
    "no_licence_claim": 10,
}

_SEVERE_SCAM_FLAGS = {
    "done_base_visa",
    "dunki_game",
    "women_good_looking",
    "upfront_wallet_fee",
    "cheque_or_equipment_fee",
}


def _flag(name: str, weight: int, snippet: str) -> dict[str, Any]:
    return {"name": name, "weight": weight, "snippet": snippet[:120].strip()}


def _find_domain_mismatch(emails: list[dict], urls: list[dict]) -> str | None:
    """Detect when a non-free email domain differs from listed corporate website domains."""
    corp_emails = [e["domain"].lower() for e in emails if not e.get("free_provider") and e.get("domain")]
    corp_urls = [
        u["domain"].lower() for u in urls
        if u.get("domain") and u["domain"].lower() not in _SOCIAL_OR_SHORT_DOMAINS
    ]
    if not corp_emails or not corp_urls:
        return None
    for ed in corp_emails:
        if not any(ed == ud or ed.endswith("." + ud) or ud.endswith("." + ed) for ud in corp_urls):
            return f"{ed} vs {corp_urls[0]}"
    return None


def _has_company_identity(folded: str, extracted: dict, beoe: dict | None) -> bool:
    if beoe and beoe.get("named_oeps"):
        return True
    if any(not e.get("free_provider", True) for e in extracted.get("emails", [])):
        return True
    if extracted.get("urls"):
        return True
    return bool(_COMPANY_IDENTITY_RE.search(folded))


def evaluate_rules(
    text: str,
    extracted: dict | None = None,
    beoe: dict | None = None,
    kind: str = "text",
) -> dict[str, Any]:
    """Score one ad with red-flag rules and BEOE status signal (capped at 100)."""
    folded = fold(text or "")
    extracted = extracted or {}
    phones = extracted.get("phones", [])
    emails = extracted.get("emails", [])
    urls = extracted.get("urls", [])
    flags: list[dict[str, Any]] = []

    if not _has_company_identity(folded, extracted, beoe):
        flags.append(_flag("no_company_identity", 10, folded[:80] or "(no company details)"))

    if phones and not emails and not urls:
        flags.append(_flag("phone_only", 15, phones[0].get("raw", phones[0].get("value", ""))))

    free_emails = [e["value"] for e in emails if e.get("free_provider")]
    if free_emails:
        flags.append(_flag("free_email", 15, free_emails[0]))

    if m := _URGENT_RE.search(folded):
        flags.append(_flag("urgent", 20, m.group(0)))

    if m := _NO_SCREENING_RE.search(folded):
        flags.append(_flag("no_screening", 25, m.group(0)))

    if m := _UPFRONT_WALLET_RE.search(folded):
        flags.append(_flag("upfront_wallet_fee", 25, m.group(0)))

    if m := _CHEQUE_EQUIPMENT_RE.search(folded):
        flags.append(_flag("cheque_or_equipment_fee", 25, m.group(0)))

    if m := _SENSITIVE_INFO_RE.search(folded):
        flags.append(_flag("sensitive_info_request", 20, m.group(0)))

    if mismatch := _find_domain_mismatch(emails, urls):
        flags.append(_flag("domain_mismatch", 20, mismatch))

    sal_match = _SALARY_RE.search(folded)
    if sal_match and not _QUALIFICATION_RE.search(folded):
        flags.append(_flag("high_salary_no_qualification", 20, sal_match.group(0)))

    if m := _DONE_BASE_RE.search(folded):
        flags.append(_flag("done_base_visa", 35, m.group(0)))

    role_match = _WOMEN_ROLE_RE.search(folded)
    app_match = _WOMEN_APPEARANCE_RE.search(folded)
    if role_match and app_match:
        flags.append(_flag("women_good_looking", 30, f"{role_match.group(0)} / {app_match.group(0)}"))

    if m := _DUNKI_RE.search(folded):
        flags.append(_flag("dunki_game", 35, m.group(0)))

    if kind == "image" and phones:
        flags.append(_flag("flyer_with_number", 10, phones[0].get("raw", phones[0].get("value", ""))))

    if beoe and (status := beoe.get("status")) in _BEOE_SIGNAL_WEIGHTS:
        flags.append(_flag(f"beoe_{status}", _BEOE_SIGNAL_WEIGHTS[status], f"BEOE status: {status}"))

    score = min(100, sum(f["weight"] for f in flags))
    scam_flags = [f for f in flags if not f["name"].startswith("beoe_")]
    core_scam_flags = [f for f in scam_flags if f["name"] != "no_company_identity"]
    scam_score = min(100, sum(f["weight"] for f in scam_flags))
    has_severe = any(f["name"] in _SEVERE_SCAM_FLAGS for f in scam_flags)

    if scam_score >= 45 or len(core_scam_flags) >= 3 or (has_severe and len(scam_flags) >= 2):
        scam_level, scam_label = "LIKELY_SCAM", "Likely Scam"
    elif scam_score >= 30 or len(core_scam_flags) >= 2:
        scam_level, scam_label = "POSSIBLE_SCAM", "Possible Scam"
    else:
        scam_level, scam_label = "LOW", "Low Scam Signals"

    scam_indicator = {
        "level": scam_level,
        "label": scam_label,
        "scam_score": scam_score,
        "reasons": [f["name"].replace("_", " ").title() for f in scam_flags],
    }
    return {"score": score, "flags": flags, "scam_indicator": scam_indicator}


def score_record(record: dict[str, Any]) -> dict[str, Any]:
    """Convenience wrapper taking a Day 1 pipeline record dict."""
    return evaluate_rules(
        text=record.get("text", ""),
        extracted=record.get("extracted"),
        beoe=record.get("beoe"),
        kind=record.get("kind", "text"),
    )
