"""Human review state, audit log, and safe blurred-image helpers (Day 4, report 8.4)."""
import hashlib
import io
import json
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter, ImageOps

from .beoe import BeoeRegistry
from .extractors import extract_all
from .images import phash
from .normalize import normalize_text
from .ocr import OcrUnavailable, ocr_image
from .rules import score_record
from .schemes import classify_record
from .snapshot import save_snapshot


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip = False
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = False

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())


def html_to_text(raw_html: str) -> str:
    parser = _TextExtractor()
    parser.feed(raw_html)
    return " ".join(parser.parts)


def analyze_ad_text(
    text: str,
    beoe_csv: Path | None = None,
    source: str = "ui://manual",
    platform: str = "manual_input",
    kind: str = "text",
    image_phash: str | None = None,
    sha256: str | None = None,
) -> dict[str, Any]:
    """Run Day 1-2 extraction, BEOE lookup, red-flag scoring, and scheme classification."""
    cleaned = normalize_text(text)
    digest = sha256 or hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
    registry = BeoeRegistry.from_csv(beoe_csv) if beoe_csv and Path(beoe_csv).exists() else None
    record = {
        "ad_id": hashlib.sha256(f"{source}|{digest}".encode()).hexdigest()[:12],
        "sha256": digest,
        "source": source,
        "original_file": source,
        "platform": platform,
        "posted_at": datetime.now(timezone.utc).isoformat(timespec="minutes"),
        "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "kind": kind,
        "phash": image_phash,
        "text": cleaned,
        "text_origin": "ocr" if kind == "image" else "text",
        "warnings": [],
        "extracted": extract_all(cleaned),
        "beoe": registry.check_text(cleaned) if registry else None,
    }
    record["risk"] = score_record(record)
    record["scheme"] = classify_record(record)
    return record


def analyze_uploaded_image(
    image_bytes: bytes,
    filename: str,
    data_dir: Path,
    beoe_csv: Path | None = None,
    lang: str = "eng+urd",
) -> dict[str, Any]:
    """Snapshot an uploaded flyer image, compute pHash, run OCR, and score it."""
    ext = Path(filename).suffix or ".png"
    entry = save_snapshot(image_bytes, data_dir, source=f"ui://{filename}", kind="image", ext=ext)
    blob = data_dir / entry["path"]
    warnings: list[str] = []
    text = ""
    try:
        text = ocr_image(blob, lang=lang)
    except OcrUnavailable as e:
        warnings.append(f"OCR unavailable: {e}")
    rec = analyze_ad_text(
        text,
        beoe_csv=beoe_csv,
        source=f"ui://{filename}",
        platform="uploaded_flyer",
        kind="image",
        image_phash=phash(blob),
        sha256=entry["sha256"],
    )
    rec["warnings"].extend(warnings)
    return rec


def append_record_jsonl(records_path: Path, record: dict[str, Any]) -> None:
    """Append an analyzed record to records.jsonl if not already present by ad_id."""
    records_path = Path(records_path)
    records_path.parent.mkdir(parents=True, exist_ok=True)
    existing_ids: set[str] = set()
    if records_path.exists():
        for line in records_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                existing_ids.add(json.loads(line).get("ad_id", ""))
    if record.get("ad_id") not in existing_ids:
        with open(records_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_audit_log(path: Path) -> list[dict[str, Any]]:
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def append_audit_entry(
    path: Path,
    group_id: str,
    reviewer: str,
    action: str,
    note: str = "",
) -> dict[str, Any]:
    """Append a human review decision ('confirm' or 'reject') to the JSONL audit log."""
    reviewer = (reviewer or "").strip()
    if not reviewer:
        raise ValueError("Reviewer name is required before recording a review decision")
    if action not in {"confirm", "reject"}:
        raise ValueError("Action must be 'confirm' or 'reject'")
    entry = {
        "group_id": group_id,
        "reviewer": reviewer,
        "action": action,
        "status": "confirmed" if action == "confirm" else "rejected",
        "note": note.strip(),
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def latest_reviews(audit_entries: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Return the latest review state per group_id."""
    latest: dict[str, dict[str, Any]] = {}
    for entry in audit_entries:
        latest[entry["group_id"]] = {
            "status": entry["status"],
            "reviewer": entry["reviewer"],
            "time": entry["time"],
            "note": entry.get("note", ""),
        }
    return latest


def render_image_bytes(image_path: Path, blurred: bool = True, radius: int = 18) -> bytes:
    """Load an image and return PNG bytes, Gaussian-blurred by default for reviewer safety."""
    with Image.open(Path(image_path)) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        if blurred:
            img = img.filter(ImageFilter.GaussianBlur(radius=radius))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()


def build_summary_rows(
    components: list[dict[str, Any]],
    ads_by_id: dict[str, dict[str, Any]],
    reviews: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build summary table rows for the Streamlit UI."""
    rows = []
    for comp in components:
        gid = comp["group_id"]
        ads = [ads_by_id[aid] for aid in comp["ad_ids"] if aid in ads_by_id]
        max_risk = max((int((a.get("risk") or {}).get("score", 0)) for a in ads), default=0)
        schemes = sorted({(a.get("scheme") or {}).get("type", "none") for a in ads} - {"none"})
        rev = reviews.get(gid, {"status": "unreviewed", "reviewer": "", "time": ""})
        rows.append({
            "group_id": gid,
            "ads": comp["size"],
            "max_risk": max_risk,
            "schemes": ", ".join(schemes) or "none",
            "selectors": len(comp["selectors"]),
            "review_status": rev["status"],
            "reviewer": rev.get("reviewer") or "",
            "reviewed_at": rev.get("time") or "",
        })
    return rows


def public_summary_rows(
    components: list[dict[str, Any]],
    ads_by_id: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Summary table rows for public viewers without audit or unverified review tags."""
    return [
        {
            "group_id": row["group_id"],
            "ads": row["ads"],
            "max_risk": row["max_risk"],
            "schemes": row["schemes"],
            "selectors": row["selectors"],
        }
        for row in build_summary_rows(components, ads_by_id, {})
    ]
