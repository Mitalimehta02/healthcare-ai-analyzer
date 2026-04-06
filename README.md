# Healthcare AI Analyzer

A production-ready AI system that reads medical PDF reports, extracts entities, and answers clinical questions using a RAG + LLM pipeline.

## What it does

1. Upload a medical PDF (lab reports, discharge summaries, etc.)
2. The system extracts text (OCR if scanned), finds medical entities, and indexes it
3. Ask any question — the system retrieves relevant context and generates an answer

## Tech Stack

| Layer | Tool |
|-------|------|
| API Server | FastAPI + Uvicorn |
| OCR / PDF | PyMuPDF + Pytesseract |
| NER | spaCy en_core_web_sm |
| Embeddings | sentence-transformers (MiniLM) |
| Vector DB | FAISS |
| LLM | google/flan-t5-base (HuggingFace) |
| Containerization | Docker + Docker Compose |

---

## Project Structure

healthcare-ai-analyzer/
├── app/
│   ├── main.py        # FastAPI routes
│   ├── ocr.py         # PDF → text extraction
│   ├── ner.py         # Medical entity extraction
│   ├── embeddings.py  # FAISS vector store
│   ├── rag.py         # Full pipeline orchestration
│   ├── llm.py         # LLM inference
│   └── models.py      # Pydantic request/response models
├── data/
│   ├── uploads/       # Uploaded PDFs (gitignored)
│   └── vectorstore/   # FAISS index (gitignored)
├── tests/
│   └── test_api.py    # API test script
├── Dockerfile
├── docker-compose.yml
├── .env
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md

---

## Run Locally (No Docker)

```powershell
# 1. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate

# 2. Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 3. Start the server
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload

# 4. Open in browser
# http://localhost:8080/docs
```

---

## Run with Docker

```powershell
# 1. Build the image
docker build -t healthcare-ai-analyzer .

# 2. Start with docker-compose (recommended)
docker-compose up --build

# 3. Stop the container
docker-compose down
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Health check |
| GET | /docs | Swagger UI |
| POST | /upload | Upload a PDF |
| POST | /ask | Ask a question |
| GET | /documents | List indexed docs |
| DELETE | /reset | Clear vector store |

### Example: Upload PDF

```powershell
curl -X POST http://localhost:8080/upload -F "file=@sample_report.pdf"
```

### Example: Ask Question

```powershell
curl -X POST http://localhost:8080/ask `
  -H "Content-Type: application/json" `
  -d "{\"question\": \"What is the patient diagnosis?\", \"top_k\": 3}"
```

---

## Run Tests

```powershell
# Make sure server is running first
uvicorn app.main:app --port 8080

# In another terminal
python tests/test_api.py
```

---

## GPU Optimization

To use a larger GPU model, change in `app/llm.py`:

```python
# For GPU (16GB+ VRAM):
llm_pipeline = pipeline(
    "text2text-generation",
    model="google/flan-t5-xl",       # larger model
    device=0,                         # GPU
    torch_dtype=torch.float16,        # half precision = 2x faster
    max_new_tokens=512
)
```

---

## Deploy to Cloud (AWS EC2)

```bash
# 1. SSH into your EC2 instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# 2. Install Docker on the server
sudo apt update && sudo apt install -y docker.io docker-compose

# 3. Copy project files (from your machine)
scp -r . ubuntu@your-ec2-ip:~/healthcare-ai-analyzer

# 4. Build and run
cd healthcare-ai-analyzer
sudo docker-compose up --build -d
```

Access at: `http://your-ec2-ip:8080`

---

## Resume Talking Points

- Built end-to-end RAG pipeline: OCR → NER → Embedding → FAISS → LLM
- Containerized with multi-stage Docker build (40% smaller image)
- REST API with FastAPI, async handlers, CORS, Pydantic validation
- Supports scanned PDF fallback via pytesseract OCR
- Vector similarity search with FAISS — persistent across restarts
- GPU-aware inference with HuggingFace Transformers
