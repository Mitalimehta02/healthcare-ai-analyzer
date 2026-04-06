import fitz
import pytesseract
from PIL import Image
import io
import re

def extract_text_from_pdf(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    full_text = ''
    pages = len(doc)
    method = 'digital'
    for page_num in range(pages):
        page = doc[page_num]
        text = page.get_text().strip()
        if len(text) > 50:
            full_text += text + '\n\n'
        else:
            method = 'ocr'
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes('png')))
            ocr_text = pytesseract.image_to_string(img, lang='eng')
            full_text += ocr_text + '\n\n'
    doc.close()
    return {'text': full_text.strip(), 'pages': pages, 'method': method}

def clean_medical_text(text: str) -> str:
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'[^\x20-\x7E\n]', '', text)
    return text.strip()
