from __future__ import annotations

import io
import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str) -> dict:
    """Extract text from a PDF, falling back to OCR for scanned pages."""
    try:
        import fitz
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "PyMuPDF is required for PDF extraction. Install dependencies with: "
            "python -m pip install -r requirements.txt"
        ) from exc

    document = fitz.open(pdf_path)
    try:
        collected_text: list[str] = []
        method = "digital"
        pages = len(document)

        for page_number in range(pages):
            page = document[page_number]
            page_text = page.get_text().strip()
            if len(page_text) > 50:
                collected_text.append(page_text)
                continue

            try:
                import pytesseract
                from PIL import Image
            except ModuleNotFoundError as exc:
                raise RuntimeError(
                    "This PDF appears to need OCR. Install pytesseract and Pillow with: "
                    "python -m pip install -r requirements.txt"
                ) from exc

            method = "ocr"
            log.info("Page %d has little text, using OCR fallback", page_number + 1)
            pixmap = page.get_pixmap(dpi=300)
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            try:
                collected_text.append(pytesseract.image_to_string(image, lang="eng"))
            except pytesseract.TesseractNotFoundError as exc:
                raise RuntimeError(
                    "This scanned PDF needs the Tesseract OCR desktop app. "
                    "Install it from https://github.com/UB-Mannheim/tesseract/wiki, "
                    "or upload a digital PDF with selectable text."
                ) from exc
    finally:
        document.close()

    text = "\n\n".join(collected_text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    # Remove only control characters, preserving medical symbols like °, µ, ±, ≥, ≤
    text = re.sub(r"[\x00-\x1f\x7f]", "", text.replace("\n", "\x00"))
    text = text.replace("\x00", "\n")

    # Extract tables if pdfplumber is available
    tables: list[dict] = []
    try:
        from app.services.table_service import extract_tables
        tables = extract_tables(pdf_path)
    except Exception:
        log.debug("Table extraction skipped or failed for %s", pdf_path)

    return {"text": text.strip(), "pages": pages, "method": method, "tables": tables}
