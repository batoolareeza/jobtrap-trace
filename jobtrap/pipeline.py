"""Day 1 pipeline: collect -> snapshot -> OCR -> extract selectors -> licence check.

Output is data/records.jsonl, one record per ad sighting. Later days add risk scoring,
the selector graph, the giant-blob guard and the review UI on top of these records.
"""
import hashlib
import json
from pathlib import Path

from .beoe import BeoeRegistry
from .collectors import LocalFolderCollector
from .extractors import extract_all
from .images import phash
from .normalize import normalize_text
from .ocr import OcrUnavailable, ocr_image


def _ad_id(original_file: str, sha: str) -> str:
    return hashlib.sha256(f"{original_file}|{sha}".encode()).hexdigest()[:12]


def process_entry(entry: dict, data_dir: Path, registry: BeoeRegistry | None,
                  use_ocr: bool = True, lang: str = "eng+urd") -> dict:
    blob = data_dir / entry["path"]
    meta = entry.get("meta", {})
    record = {
        "ad_id": _ad_id(meta.get("original_file", entry["path"]), entry["sha256"]),
        "sha256": entry["sha256"],
        "source": entry["source"],
        "original_file": meta.get("original_file"),
        "platform": meta.get("platform"),
        "posted_at": meta.get("posted_at"),
        "collected_at": entry["collected_at"],
        "kind": entry["kind"],
        "phash": None,
        "text": "",
        "text_origin": None,
        "warnings": [],
    }
    if entry["kind"] == "image":
        record["phash"] = phash(blob)
        if use_ocr:
            try:
                record["text"] = normalize_text(ocr_image(blob, lang))
                record["text_origin"] = "ocr"
            except OcrUnavailable as e:
                record["warnings"].append(f"ocr skipped: {e}")
    else:
        record["text"] = normalize_text(blob.read_text(encoding="utf-8", errors="replace"))
        record["text_origin"] = "text"

    record["extracted"] = extract_all(record["text"])
    record["beoe"] = registry.check_text(record["text"]) if registry else None
    return record


def ingest_folder(input_dir, data_dir, beoe_csv=None, use_ocr: bool = True,
                  lang: str = "eng+urd") -> list[dict]:
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    registry = BeoeRegistry.from_csv(beoe_csv) if beoe_csv else None
    entries = LocalFolderCollector(data_dir).collect(input_dir)
    records = [process_entry(e, data_dir, registry, use_ocr, lang) for e in entries]
    with open(data_dir / "records.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return records
