"""BEOE OEP licence lookup. This is ONE signal, never a verdict (report Section 3.2):
some licensed agents break rules, and the public list can lag behind reality."""
import csv
import difflib
import re
from dataclasses import dataclass
from pathlib import Path

from .normalize import normalize_text

LICENCE_RE = re.compile(
    r"(?:\blicen[cs]e|\blic|لائسنس)\b\.?\s*(?:no\.?|number|num|#|نمبر)?\s*[:#\-]?\s*(\d{3,5})\b", re.I
)
_NOISE = re.compile(
    r"\b(pvt|private|ltd|limited|co|company|oep|overseas employment promoters?|"
    r"overseas employment promoter|employment promoters?|the)\b"
)


@dataclass(frozen=True)
class Oep:
    licence_no: str
    name: str
    status: str
    city: str = ""

    @property
    def is_active(self) -> bool:
        return self.status.strip().lower() == "active"


def normalize_name(name: str) -> str:
    name = normalize_text(name).lower().replace("&", " and ")
    name = re.sub(r"[^\w\s]", " ", name)
    name = _NOISE.sub(" ", name)
    return re.sub(r"\s+", " ", name).strip()


class BeoeRegistry:
    def __init__(self, oeps: list[Oep]):
        self.oeps = oeps
        self._by_no = {o.licence_no: o for o in oeps}
        self._names = [(normalize_name(o.name), o) for o in oeps]

    @classmethod
    def from_csv(cls, path) -> "BeoeRegistry":
        with open(Path(path), newline="", encoding="utf-8") as f:
            rows = [Oep(r["licence_no"].strip(), r["name"].strip(), r["status"].strip(),
                        r.get("city", "").strip()) for r in csv.DictReader(f)]
        return cls(rows)

    def by_licence(self, licence_no: str):
        return self._by_no.get(str(licence_no).strip())

    def match_name(self, name: str, cutoff: float = 0.88):
        """Fuzzy match one agency name. Returns (Oep, score) or None."""
        target = normalize_name(name)
        best, best_score = None, 0.0
        for norm, oep in self._names:
            score = difflib.SequenceMatcher(None, target, norm).ratio()
            if score > best_score:
                best, best_score = oep, score
        return (best, round(best_score, 3)) if best and best_score >= cutoff else None

    def check_text(self, text: str) -> dict:
        """Look for licence numbers and known agency names inside an ad."""
        text = normalize_text(text)
        norm_text = " " + normalize_name(text) + " "
        claimed = sorted(set(LICENCE_RE.findall(text)))
        licence_hits = []
        for no in claimed:
            oep = self.by_licence(no)
            licence_hits.append({"licence_no": no, "found": oep is not None,
                                 "name": oep.name if oep else None,
                                 "status": oep.status if oep else None})
        named = [{"licence_no": o.licence_no, "name": o.name, "status": o.status}
                 for norm, o in self._names if len(norm) >= 6 and f" {norm} " in norm_text]

        mismatch = False
        found_hits = [h for h in licence_hits if h["found"]]
        if found_hits and named:
            named_nos = {n["licence_no"] for n in named}
            mismatch = not any(h["licence_no"] in named_nos for h in found_hits)

        if mismatch:
            status = "licence_name_mismatch"
        elif found_hits:
            status = "licensed_active" if any(h["status"].lower() == "active" for h in found_hits) \
                else "licence_inactive"
        elif claimed:
            status = "licence_claimed_not_in_list"
        elif named:
            status = "licensed_active" if any(n["status"].lower() == "active" for n in named) \
                else "licence_inactive"
        else:
            status = "no_licence_claim"
        return {"status": status, "licence_claims": licence_hits, "named_oeps": named,
                "note": "signal only: a human must decide (report Section 3.2)"}
