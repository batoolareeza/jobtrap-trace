"""Pattern-based selector extraction (P1: patterns reach F1 0.997 for phone numbers).

Selectors are the small clues that link ads together: phone, WhatsApp, wallet
number, IBAN, email, URL. We deliberately do NOT extract CNIC numbers or other
personal identity data (see ethics rules, report Section 8.4).
"""
import re
from urllib.parse import urlparse

from .normalize import deobfuscate, normalize_text

# +92 / 0092 / 92 / 0 then a 3xx mobile prefix then 7 digits, with loose separators
MOBILE_RE = re.compile(
    r"(?<!\d)(?:\+\s?92|0092|92|0)[\s\-.]*\(?(3\d{2})\)?(?:[\s\-.]*\d){7}(?!\d)"
)
_OBFUSCATED_MOBILE_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:\+\s?92|0092|92|[0Oo])[\s\-./,]*\(?3[0-9Oo]{2}\)?(?:[\s\-./,]*[0-9Oo]){7}(?![A-Za-z0-9])"
)
LANDLINE_RE = re.compile(
    r"(?<!\d)(?:\+\s?92|0092|92|0)[\s\-.]*\(?(21|22|41|42|51|52|55|61|81|91)\)?[\s\-.]*(\d{3,4})[\s\-.]?(\d{4})(?!\d)"
)
IBAN_RE = re.compile(r"(?<![A-Za-z0-9])PK\s?\d{2}\s?[A-Z]{4}(?:\s?\d{4}){4}(?!\d)", re.I)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
URL_RE = re.compile(
    r"(?:https?://|www\.)[^\s<>\"')\]]+"
    r"|(?:wa\.me|t\.me|bit\.ly|linktr\.ee|facebook\.com|fb\.com|fb\.me|tiktok\.com|instagram\.com|youtube\.com)/[^\s<>\"')\]]+",
    re.I,
)

WHATSAPP_RE = re.compile(
    r"(whats\s?-?app|watsapp|whatsap|wtsp|wa\.me|\bwa\b|واٹس\s?ایپ|وٹس\s?ایپ|واٹسایپ)", re.I
)
WALLET_PROVIDERS = [
    ("easypaisa", re.compile(r"easy\s?-?pai?sa|easypaise|ezpaisa|ایزی\s?پیسہ", re.I)),
    ("jazzcash", re.compile(r"jazz\s?-?cash|jazzcsh|جاز\s?کیش", re.I)),
    ("sadapay", re.compile(r"sada\s?pay", re.I)),
    ("nayapay", re.compile(r"naya\s?pay", re.I)),
    ("upaisa", re.compile(r"\bu\s?-?paisa\b", re.I)),
]
FREE_EMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.uk", "hotmail.com", "live.com",
    "outlook.com", "icloud.com", "proton.me", "protonmail.com", "mail.com", "yandex.com",
}


def normalize_pk_number(raw: str) -> str:
    """Return +92XXXXXXXXXX for any accepted Pakistani number format."""
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("0092"):
        digits = digits[4:]
    elif digits.startswith("92"):
        digits = digits[2:]
    elif digits.startswith("0"):
        digits = digits[1:]
    return "+92" + digits


def iban_checksum_ok(iban: str) -> bool:
    iban = re.sub(r"\s", "", iban).upper()
    if len(iban) != 24 or not iban.startswith("PK"):
        return False
    rearranged = iban[4:] + iban[:4]
    numeric = "".join(str(int(c, 36)) for c in rearranged)
    return int(numeric) % 97 == 1


def make_pk_iban(bank4: str, account16: str) -> str:
    """Build a checksum-valid PK IBAN (used by tests and the synthetic generator)."""
    bban = bank4.upper() + account16
    numeric = "".join(str(int(c, 36)) for c in bban + "PK00")
    check = 98 - (int(numeric) % 97)
    return f"PK{check:02d}{bban}"


def _overlaps(span, taken):
    return any(span[0] < t[1] and t[0] < span[1] for t in taken)


def _keyword_near(text, start, end, pattern, prev_end, next_start, before=35, after=14):
    """A label usually sits just before a number ('WhatsApp: 0300...').
    A label between two numbers belongs to the NEXT one. Only after the LAST number
    do we accept a trailing label like '0300... (WhatsApp)'."""
    left = text[max(prev_end, start - before):start]
    if pattern.search(left):
        return True
    if next_start < len(text):
        return False
    m = pattern.search(text[end:end + after])
    return bool(m and m.start() <= 4)


def extract_ibans(text: str):
    out = []
    for m in IBAN_RE.finditer(text):
        value = re.sub(r"\s", "", m.group()).upper()
        out.append({"value": value, "checksum_ok": iban_checksum_ok(value), "span": m.span()})
    return out


def _unmask_obfuscated_phones(text: str) -> str:
    """Undo real-world 'O' -> '0' and '/' or ',' spacing tricks inside mobile-like spans."""
    def _fix(m: re.Match) -> str:
        s = m.group(0)
        if sum(c.isdigit() for c in s) < 6:
            return s
        return re.sub(r"[Oo]", "0", s).replace("/", " ").replace(",", " ")
    return _OBFUSCATED_MOBILE_RE.sub(_fix, text)


def extract_phones(text: str, mask_spans=()):
    """Find phone numbers, tag the ones used for WhatsApp or a mobile wallet."""
    text = _unmask_obfuscated_phones(text)
    found = []
    taken = list(mask_spans)
    for kind, regex in (("mobile", MOBILE_RE), ("landline", LANDLINE_RE)):
        for m in regex.finditer(text):
            if _overlaps(m.span(), taken):
                continue
            taken.append(m.span())
            found.append({"raw": m.group().strip(), "value": normalize_pk_number(m.group()),
                          "kind": kind, "span": m.span()})
    found.sort(key=lambda p: p["span"][0])
    for i, p in enumerate(found):
        prev_end = found[i - 1]["span"][1] if i else 0
        next_start = found[i + 1]["span"][0] if i + 1 < len(found) else len(text)
        s, e = p["span"]
        p["whatsapp"] = _keyword_near(text, s, e, WHATSAPP_RE, prev_end, next_start)
        p["wallet"] = None
        for name, pat in WALLET_PROVIDERS:
            if _keyword_near(text, s, e, pat, prev_end, next_start, before=35):
                p["wallet"] = name
                break
    return found


def extract_emails(text: str):
    out, seen = [], set()
    for m in EMAIL_RE.finditer(text):
        value = m.group().lower().rstrip(".")
        if value in seen:
            continue
        seen.add(value)
        domain = value.split("@", 1)[1]
        out.append({"value": value, "domain": domain, "free_provider": domain in FREE_EMAIL_DOMAINS})
    return out


def extract_urls(text: str, email_spans=()):
    out, seen = [], set()
    for m in URL_RE.finditer(text):
        if _overlaps(m.span(), email_spans):
            continue
        raw = m.group().rstrip(".,;:!?")
        url = raw if raw.lower().startswith("http") else "http://" + raw
        domain = (urlparse(url).netloc or "").lower().removeprefix("www.")
        if raw in seen or not domain:
            continue
        seen.add(raw)
        out.append({"value": raw, "domain": domain})
    return out


def extract_all(text: str) -> dict:
    """Run every extractor and also return a flat set of typed selectors for graph linking."""
    text = _unmask_obfuscated_phones(deobfuscate(normalize_text(text)))
    ibans = extract_ibans(text)
    phones = extract_phones(text, mask_spans=[i["span"] for i in ibans])
    email_spans = [m.span() for m in EMAIL_RE.finditer(text)]
    emails = extract_emails(text)
    urls = extract_urls(text, email_spans)

    selectors = set()
    for p in phones:
        selectors.add(f"phone:{p['value']}")
        if p["whatsapp"]:
            selectors.add(f"whatsapp:{p['value']}")
        if p["wallet"]:
            selectors.add(f"wallet:{p['wallet']}:{p['value']}")
    for i in ibans:
        selectors.add(f"iban:{i['value']}")
    for e in emails:
        selectors.add(f"email:{e['value']}")
    for u in urls:
        selectors.add(f"domain:{u['domain']}")

    clean = lambda items: [{k: v for k, v in d.items() if k != "span"} for d in items]
    return {
        "phones": clean(phones),
        "emails": emails,
        "urls": urls,
        "ibans": clean(ibans),
        "selectors": sorted(selectors),
    }
