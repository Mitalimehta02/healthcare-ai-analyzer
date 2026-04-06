FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1 \
    libglib2.0-0 \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir torch==2.3.0 --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir \
    fastapi==0.111.0 \
    uvicorn==0.29.0 \
    python-multipart==0.0.9 \
    pydantic==2.7.1 \
    pytesseract==0.3.10 \
    PyMuPDF==1.24.3 \
    Pillow==10.3.0

RUN pip install --no-cache-dir \
    numpy==1.26.4 \
    spacy==3.7.4 \
    sentence-transformers==3.0.0 \
    faiss-cpu==1.8.0

RUN pip install --no-cache-dir \
    langchain==0.2.1 \
    langchain-community==0.2.1 \
    transformers==4.41.0 \
    accelerate==0.30.0 \
    python-dotenv==1.0.1 \
    httpx==0.27.0 \
    fpdf2==2.7.9

RUN pip install --no-cache-dir https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl

COPY app/ ./app/

RUN mkdir -p data/uploads data/vectorstore

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
