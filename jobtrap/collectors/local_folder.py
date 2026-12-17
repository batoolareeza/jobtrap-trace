"""Collector for items a person saved by hand (flyer screenshots, copied ad text).

This is the main REAL-data route for the project: public pages only, saved manually,
no fake accounts, no contact with suspects. An optional <file>.meta.json next to a
file can hold {"source_url": ..., "platform": ..., "posted_at": ...}.
"""
import json
from pathlib import Path

from ..snapshot import save_snapshot
from .base import Collector

TEXT_EXT = {".txt", ".md"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}


class LocalFolderCollector(Collector):
    name = "local_folder"

    def collect(self, input_dir) -> list[dict]:
        input_dir = Path(input_dir)
        entries = []
        for path in sorted(input_dir.rglob("*")):
            ext = path.suffix.lower()
            if not path.is_file() or (ext not in TEXT_EXT and ext not in IMAGE_EXT):
                continue
            meta = {}
            sidecar = path.with_name(path.name + ".meta.json")
            if sidecar.exists():
                meta = json.loads(sidecar.read_text(encoding="utf-8"))
            source = meta.get("source_url") or f"file://{path.name}"
            entry = save_snapshot(
                path.read_bytes(), self.data_dir, source=source,
                kind="image" if ext in IMAGE_EXT else "text", ext=ext,
                meta={**meta, "original_file": str(path.relative_to(input_dir))},
            )
            entries.append(entry)
        return entries
