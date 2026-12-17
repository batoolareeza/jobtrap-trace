"""OCR for flyer images (P6: image flyers are the most common ad format in Pakistan)."""
from pathlib import Path

from PIL import Image, ImageOps


class OcrUnavailable(RuntimeError):
    pass


def _prepare(img: Image.Image) -> Image.Image:
    img = ImageOps.exif_transpose(img).convert("L")
    if min(img.size) < 900:                      # small flyers OCR badly, upscale first
        scale = 900 / min(img.size)
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    return ImageOps.autocontrast(img)


def available_languages() -> list[str]:
    try:
        import pytesseract
        return pytesseract.get_languages(config="")
    except Exception:
        return []


def ocr_image(path, lang: str = "eng+urd") -> str:
    """Read text from a flyer. Falls back to English if Urdu data is not installed."""
    try:
        import pytesseract
    except ImportError as e:
        raise OcrUnavailable("pytesseract is not installed") from e
    langs = available_languages()
    if not langs:
        raise OcrUnavailable("tesseract binary not found (install tesseract-ocr)")
    wanted = [l for l in lang.split("+") if l in langs] or ["eng"]
    with Image.open(Path(path)) as img:
        return pytesseract.image_to_string(_prepare(img), lang="+".join(wanted)).strip()
