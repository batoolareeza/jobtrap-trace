"""Evidence-style snapshots: save raw bytes once, hash them, log every sighting.

P3 saved snapshots before parsing, P5 stored each image once, P6 says investigators
need preserved evidence. The blob is stored once by SHA-256, but every sighting
(different URL, same flyer) gets its own manifest line, because reuse is a link clue.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save_snapshot(content: bytes, data_dir, source: str, kind: str = "text",
                  ext: str = "bin", meta: dict | None = None) -> dict:
    data_dir = Path(data_dir)
    digest = sha256_bytes(content)
    blob = data_dir / "raw" / digest[:2] / f"{digest}.{ext.lstrip('.')}"
    duplicate_blob = blob.exists()
    if not duplicate_blob:
        blob.parent.mkdir(parents=True, exist_ok=True)
        blob.write_bytes(content)
    entry = {
        "sha256": digest,
        "path": str(blob.relative_to(data_dir)),
        "source": source,
        "kind": kind,
        "collected_at": utc_now(),
        "size_bytes": len(content),
        "duplicate_blob": duplicate_blob,
        "meta": meta or {},
    }
    with open(data_dir / "manifest.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_manifest(data_dir) -> list[dict]:
    path = Path(data_dir) / "manifest.jsonl"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def verify_manifest(data_dir) -> list[str]:
    """Re-hash every stored blob. Returns a list of problems (empty list means all good)."""
    data_dir = Path(data_dir)
    problems = []
    for entry in read_manifest(data_dir):
        blob = data_dir / entry["path"]
        if not blob.exists():
            problems.append(f"missing: {entry['path']}")
        elif sha256_bytes(blob.read_bytes()) != entry["sha256"]:
            problems.append(f"hash mismatch: {entry['path']}")
    return problems
