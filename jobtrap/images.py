"""Image fingerprints. pHash stays almost the same after resize or recompression,
so a reused flyer is found even when the file bytes differ (P5)."""
from pathlib import Path

import imagehash
from PIL import Image


def phash(path) -> str:
    with Image.open(Path(path)) as img:
        return str(imagehash.phash(img.convert("RGB")))


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")
