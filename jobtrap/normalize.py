"""Text cleanup so extractors and rules see one consistent form."""
import re
import unicodedata

_DIGITS = {}
for _i, _cp in enumerate(range(0x0660, 0x066A)):   # Arabic-Indic digits
    _DIGITS[_cp] = str(_i)
for _i, _cp in enumerate(range(0x06F0, 0x06FA)):   # Persian / Urdu digits
    _DIGITS[_cp] = str(_i)

_INVISIBLE = dict.fromkeys(
    [0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x202A, 0x202B, 0x202C, 0xFEFF], None
)

_OBFUSCATION = [
    (re.compile(r"\s*[\(\[\{]\s*at\s*[\)\]\}]\s*", re.I), "@"),
    (re.compile(r"\s*[\(\[\{]\s*dot\s*[\)\]\}]\s*", re.I), "."),
    (re.compile(r"\s+dot\s+(com|pk|net|org)\b", re.I), r".\1"),
]


def normalize_text(text: str) -> str:
    """Unicode normalise, convert Urdu/Arabic digits to ASCII, drop invisible chars."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(_DIGITS).translate(_INVISIBLE)
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    return text.strip()


def deobfuscate(text: str) -> str:
    """Undo easy tricks like 'name (at) gmail dot com'."""
    for pattern, repl in _OBFUSCATION:
        text = pattern.sub(repl, text)
    return text


def fold(text: str) -> str:
    """Lowercase and squash stretched letters ('visaaaa' -> 'visa') for keyword matching.

    Roman Urdu has no standard spelling, so rules should run on folded text.
    """
    text = normalize_text(text).lower()
    text = re.sub(r"(.)\1{2,}", r"\1", text)
    return re.sub(r"\s+", " ", text)
