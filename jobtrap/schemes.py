"""Possible scheme classification with confidence (Day 2, report Section 7 & 8).

From inside Pakistan it is often impossible to distinguish fraud, smuggling,
and trafficking from an ad alone (report Section 2.1). This module assigns a
possible scheme type and confidence score as an investigative aid, never a verdict.
"""
import re
from typing import Any

from .normalize import fold

SCHEME_TYPES = ("done_base_visa", "dunki", "women_jobs", "generic_fraud", "none")

_DONE_BASE_CUES = [
    re.compile(r"\b(?:done\s*base|reach\s*base)\b|ڈن\s*بیس|ریچ\s*بیس", re.I),
    re.compile(r"\b(?:guaranteed?\s+visa|visa\s+guarante[ed]?|100%\s*visa|confirm\s+visa)\b|ویز[ہ|ا]\s*گارنٹی|پکا\s*ویز[ہ|ا]", re.I),
    re.compile(r"\b(?:pay\s+after\s+visa|visa\s+lagne\s+ke\s+baad(?:\s+payment)?)\b", re.I),
]

_DUNKI_CUES = [
    re.compile(r"\b(?:dunki|donkey\s+route)\b|ڈنکی", re.I),
    re.compile(r"\b(?:the\s+game|game\s+lagway?en?|game\s+guaranteed?)\b|گیم\s*گارنٹی|گیم", re.I),
    re.compile(r"\b(?:hundi|hawala)\b|ہنڈی|حوالہ", re.I),
    re.compile(r"\b(?:after\s+arrival|pohanchne\s+ke\s+baad|europe\s+travel\s+service|illegal\s+(?:border|entry|route))\b|پہنچنے\s+کے\s+بعد", re.I),
]

_WOMEN_CUES = [
    re.compile(r"\b(?:female\s+staff|ladies\s+staff|girls?\s+(?:needed|required))\b|خواتین\s*اسٹاف|لڑکیاں\s*درکار", re.I),
    re.compile(r"\b(?:good\s*looking|smart\s+(?:girls?|female)|attractive)\b|خوبصورت", re.I),
    re.compile(r"\b(?:age\s*1[89]\s*[-–to]+\s*2[0-6]|umar\s*1[89]\s*[-–to]+\s*2[0-6])\b|عمر\s*1[89]\s*(?:سے|تا)\s*2[0-6]", re.I),
    re.compile(r"\b(?:receptionist|secretary|beautician|cabin\s+crew|air\s*hostess)\b|ریسیپشنسٹ|بیوٹیشن|کیبن\s*کریو", re.I),
]

_GENERIC_FRAUD_CUES = [
    re.compile(r"\b(?:offer\s+letter\s+within\s+24|24\s*ghant[ae]y?\s*(?:mein|me)\s*offer\s*letter)\b|24\s*گھنٹے\s*میں\s*آفر\s*لیٹر", re.I),
    re.compile(r"\b(?:registration\s+fee|processing\s+fee|advance\s+fee|file\s+charges?)\b|رجسٹریشن\s*فیس", re.I),
    re.compile(r"\b(?:no\s+interview|koi\s+interview\s+nahi|no\s+ielts|ielts\s+nahi)\b|کوئی\s+انٹرویو\s+نہیں|آئیلٹس\s+نہیں", re.I),
    re.compile(r"\b(?:easypaisa|jazzcash)\b|ایزی\s*پیسہ|جاز\s*کیش", re.I),
]


def _hits(folded: str, patterns: list[re.Pattern]) -> list[str]:
    matched = []
    for pat in patterns:
        if m := pat.search(folded):
            matched.append(m.group(0).strip())
    return matched


def classify_scheme(text: str, risk: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return possible scheme type and confidence in [0.0, 0.95]."""
    folded = fold(text or "")
    risk_score = int((risk or {}).get("score", 0))
    flag_names = {f.get("name") for f in (risk or {}).get("flags", [])}

    candidates: list[tuple[str, float, list[str]]] = []

    db_hits = _hits(folded, _DONE_BASE_CUES)
    if db_hits:
        conf = min(0.95, 0.65 + 0.12 * (len(db_hits) - 1))
        candidates.append(("done_base_visa", conf, db_hits))

    dk_hits = _hits(folded, _DUNKI_CUES)
    if dk_hits:
        conf = min(0.95, 0.62 + 0.12 * (len(dk_hits) - 1))
        candidates.append(("dunki", conf, dk_hits))

    wm_hits = _hits(folded, _WOMEN_CUES)
    # Require >=2 women-specific cues (or the combined women_good_looking flag)
    # so an ordinary receptionist listing does not get flagged as trafficking.
    if len(wm_hits) >= 2 or "women_good_looking" in flag_names:
        conf = min(0.95, 0.60 + 0.11 * max(0, len(wm_hits) - 2))
        candidates.append(("women_jobs", conf, wm_hits))

    if candidates:
        candidates.sort(key=lambda item: (item[1], len(item[2])), reverse=True)
        scheme_type, conf, evidence = candidates[0]
        return {"type": scheme_type, "confidence": round(conf, 2), "evidence": evidence}

    gf_hits = _hits(folded, _GENERIC_FRAUD_CUES)
    if gf_hits or risk_score >= 40:
        extra = 0.08 * len(gf_hits) + (0.15 if risk_score >= 60 else 0.05 if risk_score >= 40 else 0.0)
        conf = min(0.90, 0.50 + extra)
        evidence = gf_hits or [f"risk_score={risk_score}"]
        return {"type": "generic_fraud", "confidence": round(conf, 2), "evidence": evidence}

    safe_conf = round(max(0.55, 0.90 - risk_score / 100.0), 2)
    return {"type": "none", "confidence": safe_conf, "evidence": []}


def classify_record(record: dict[str, Any]) -> dict[str, Any]:
    """Convenience wrapper taking a pipeline record (with optional ``risk``)."""
    return classify_scheme(record.get("text", ""), risk=record.get("risk"))
