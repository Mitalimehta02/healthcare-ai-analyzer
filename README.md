# Healthcare AI Analyzer

> End-to-end AI pipeline for medical PDF analysis — OCR + NER + Graph RAG + MCP Intent Router

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## What It Does

Upload any medical PDF (lab reports, discharge summaries, prescriptions).
Ask questions in natural language. Get accurate, grounded answers.

The system intelligently routes each question to the right retrieval strategy:
- **Summarise** questions → full document summary
- **Relationship** questions → Graph RAG (2-hop entity traversal)
- **Specific fact** questions → FAISS dense vector retrieval

---

## Architecture
---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| API Server | FastAPI + Uvicorn |
| OCR | PyMuPDF + Pytesseract |
| NER | spaCy en_core_web_sm |
| Embeddings | sentence-transformers (MiniLM-L6-v2) |
| Vector DB | FAISS (IndexFlatL2) |
| Knowledge Graph | NetworkX DiGraph |
| LLM | HuggingFace flan-t5-base (GPU-ready) |
| Intent Router | MCP Server (keyword + LLM routing) |
| Frontend | Streamlit |
| Deployment | Docker + Docker Compose |

---

## Quick Start

### Local (Python)
`ash
git clone https://github.com/YOUR_USERNAME/healthcare-ai-analyzer.git
cd healthcare-ai-analyzer
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --host 0.0.0.0 --port 8080
# Open http://localhost:8080/docs
`

### Streamlit UI
`ash
streamlit run streamlit_app.py
# Open http://localhost:8501
`

### Docker
`ash
docker build -t healthcare-ai .
docker run -d -p 8080:8000 -v C:\Users\HP\healthcare-ai-analyzer/data:/app/data healthcare-ai
`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Health check |
| POST | /upload | Upload and process PDF |
| POST | /ask | Ask a question (MCP routed) |
| GET | /documents | List indexed documents |
| GET | /graph | Knowledge graph stats |
| DELETE | /reset | Clear all data |

### Example
`ash
# Upload
curl -X POST http://localhost:8080/upload -F "file=@report.pdf"

# Ask (auto-routed by MCP)
curl -X POST http://localhost:8080/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the patient diagnosis?", "top_k": 3}'
`

---

## Response Example
`json
{
  "answer": "Type 2 Diabetes Mellitus",
  "sources": ["Patient has Diagnosis: Type 2 Diabetes..."],
  "tool_used": "direct_qa",
  "graph_entities": ["creatinine", "metformin", "hba1c"],
  "method": "direct_qa"
}
`

---

## GPU Upgrade

Change 2 lines in pp/llm.py:
`python
model = "mistralai/Mistral-7B-Instruct-v0.2"
device = 0  # GPU
`

---

## Project Structure
---

## License

MIT License — see [LICENSE](LICENSE)
