import io
import re


def extract_text_from_pdf(pdf_path: str) -> dict:
    try:
        import fitz
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "PyMuPDF is required for PDF extraction. Install dependencies with: "
            "python -m pip install -r requirements.txt"
        ) from exc

    document = fitz.open(pdf_path)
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
            document.close()
            raise RuntimeError(
                "This PDF appears to need OCR. Install pytesseract and Pillow with: "
                "python -m pip install -r requirements.txt"
            ) from exc

        method = "ocr"
        pixmap = page.get_pixmap(dpi=300)
        image = Image.open(io.BytesIO(pixmap.tobytes("png")))
        try:
            collected_text.append(pytesseract.image_to_string(image, lang="eng"))
        except pytesseract.TesseractNotFoundError as exc:
            document.close()
            raise RuntimeError(
                "This scanned PDF needs the Tesseract OCR desktop app. "
                "Install it from https://github.com/UB-Mannheim/tesseract/wiki, "
                "or upload a digital PDF with selectable text."
            ) from exc

    document.close()
    text = "\n\n".join(collected_text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    text = re.sub(r"[^\x20-\x7E\n]", "", text)
    return {"text": text.strip(), "pages": pages, "method": method}
