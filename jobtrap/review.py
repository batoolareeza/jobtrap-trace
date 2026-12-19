"""Human review state, audit log, and safe blurred-image helpers (Day 4, report 8.4)."""
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter, ImageOps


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
