"""Weak labelling and selector masking (Day 3, report Section 4.4 / P4).

Weak label rule (SPEC Day 3):
    risky = 1 if (selector reused across 3+ unrelated sources OR licence inactive/unknown)
              AND (2+ red flags)
All phone, wallet, IBAN, email, and URL selectors are masked before model
training so classifiers learn deceptive language rather than contact shortcuts.
"""
from collections import defaultdict
from typing import Any

from .extractors import EMAIL_RE, IBAN_RE, LANDLINE_RE, MOBILE_RE, URL_RE, _unmask_obfuscated_phones
from .normalize import deobfuscate, normalize_text
from .rules import score_record

BAD_LICENCE_STATUSES = {
    "licence_inactive",
    "licence_claimed_not_in_list",
    "licence_name_mismatch",
}

# Order matters: mask IBANs, emails, and URLs before phones so phone regexes
# never eat digits inside an IBAN or wa.me URL.
_MASK_PATTERNS = [
    (IBAN_RE, " <IBAN> "),
    (EMAIL_RE, " <EMAIL> "),
    (URL_RE, " <URL> "),
    (MOBILE_RE, " <PHONE> "),
    (LANDLINE_RE, " <PHONE> "),
]


def mask_selectors(text: str) -> str:
    """Replace phone/wallet numbers, IBANs, emails, and URLs with placeholders."""
    cleaned = _unmask_obfuscated_phones(deobfuscate(normalize_text(text or "")))
    for pattern, token in _MASK_PATTERNS:
        cleaned = pattern.sub(token, cleaned)
    return " ".join(cleaned.split())


def selector_source_counts(records: list[dict[str, Any]]) -> dict[str, int]:
    """Count distinct ad sources per selector (deduped by sha256 when present)."""
    seen_sha: set[str] = set()
    sources_by_selector: dict[str, set[str]] = defaultdict(set)
    for r in records:
        sha = r.get("sha256")
        if sha:
            if sha in seen_sha:
                continue
            seen_sha.add(sha)
        src = r.get("source") or r.get("ad_id") or r.get("original_file") or ""
        for sel in (r.get("extracted") or {}).get("selectors", []):
            sources_by_selector[sel].add(str(src))
    return {sel: len(srcs) for sel, srcs in sources_by_selector.items()}


def assign_weak_labels(
    records: list[dict[str, Any]],
    min_sources: int = 3,
    min_flags: int = 2,
) -> list[dict[str, Any]]:
    """Compute weak_label (0/1) and masked_text for every record."""
    counts = selector_source_counts(records)
    out: list[dict[str, Any]] = []
    for r in records:
        risk = r.get("risk") or score_record(r)
        flag_count = len(risk.get("flags", []))
        selectors = (r.get("extracted") or {}).get("selectors", [])
        reused_selector = any(counts.get(sel, 0) >= min_sources for sel in selectors)
        beoe_status = (r.get("beoe") or {}).get("status", "")
        bad_licence = beoe_status in BAD_LICENCE_STATUSES
        weak_label = int((reused_selector or bad_licence) and flag_count >= min_flags)
        out.append({
            "ad_id": r.get("ad_id", ""),
            "weak_label": weak_label,
            "masked_text": mask_selectors(r.get("text", "")),
            "reused_selector": reused_selector,
            "bad_licence": bad_licence,
            "flag_count": flag_count,
            "risk_score": risk.get("score", 0),
        })
    return out
