# Healthcare AI Analyzer

A clean Streamlit application for analyzing healthcare PDFs with OCR, medical entity extraction, table parsing, lightweight graph reasoning, evidence-based question answering, and HIPAA-aware privacy controls.

This version is intentionally simple: no React frontend, no MongoDB, no cloud services, and no API keys required for the demo. It is designed to be easy for recruiters, professors, and interviewers to run.

## Highlights

- Upload a medical PDF or use the built-in sample clinical note.
- Extract text from digital PDFs and scanned PDFs using PyMuPDF and Tesseract OCR.
- Detect medical entities such as conditions, medications, lab tests, and lab values.
- Extract structured tables from lab reports using pdfplumber.
- Build a small relationship graph from entities that appear together in clinical sentences.
- Ask questions and retrieve the most relevant document evidence, enriched with graph context.
- Enable HIPAA-aware privacy mode to mask common PHI patterns before analysis.
- Preview an audit event with a hashed document reference instead of raw patient data.
- Run an NER evaluation benchmark against a gold standard dataset.

## Demo

### Public Link For Recruiters

`localhost` links only work on your own computer. To give recruiters a clickable link, deploy this app on Streamlit Community Cloud:

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/).
3. Click **New app**.
4. Select this repository.
5. Set the main file path to:

```text
streamlit_app.py
```

6. Deploy the app.
7. Copy the generated public URL and add it here:

```text
Live Demo: https://your-app-name.streamlit.app
```

You can also add that same link to your resume, LinkedIn, and GitHub profile.

### Run Locally

```bash
git clone https://github.com/Mitalimehta02/healthcare-ai-analyzer.git
cd healthcare-ai-analyzer

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local Streamlit URL shown in the terminal, usually:

```text
http://localhost:8501
```

Optional, for stronger spaCy entity detection:

```bash
python -m spacy download en_core_web_sm
```

The app still works without that model by falling back to a lightweight blank spaCy pipeline plus custom medical rules.

## Project Structure

```text
healthcare-ai-analyzer/
├── app/
│   └── services/
│       ├── graph_service.py      # clinical relationship graph
│       ├── ner_service.py        # medical entity and lab value extraction
│       ├── ocr_service.py        # PDF text extraction and OCR fallback
│       ├── privacy.py            # PHI redaction and audit helpers
│       └── table_service.py      # table extraction via pdfplumber
├── data/
│   └── gold_standard.json        # annotated dataset for NER evaluation
├── eval/
│   └── benchmark.py              # NER evaluation harness (P/R/F1)
├── tests/
│   ├── test_benchmark.py
│   ├── test_pipeline.py
│   ├── test_privacy.py
│   └── test_table_service.py
├── sample_report.pdf
├── streamlit_app.py
├── requirements.txt
└── README.md
```

## Architecture Overview

```text
[PDF Upload / Sample Note]
         │
         ▼
  ocr_service.extract_text_from_pdf
  (PyMuPDF digital → Tesseract OCR fallback)
         │
    ┌────┴──────────────────┐
    ▼                       ▼
  table_service          privacy.redact_phi
  (pdfplumber)           (if privacy mode on)
    │                       │
    │              ┌────────┼─────────────┐
    │              ▼        ▼             ▼
    │          ner_service  graph_service  text chunker
    │          (entities)   (co-occurrence) (for QA)
    │              │        │             │
    └──────────────┴────────┴─────────────┘
                         │
                         ▼
                   Streamlit UI
         (Analyze, Ask, Tables, HIPAA, Text)
```

## Evaluation

Run the NER evaluation benchmark against the gold standard dataset:

```bash
python -m eval.benchmark
```

Sample output:

```text
============================================================
  Healthcare AI Analyzer — NER Evaluation Report
============================================================

Document       Prec  Recall     F1   TP  FP  FN
-----------------------------------------------
note_001      85.71% 85.71% 85.71%    6   1   1
note_002      66.67% 66.67% 66.67%    4   2   2
...
-----------------------------------------------
OVERALL       75.00% 70.00% 72.41%   28  10  12

Documents evaluated: 6
============================================================
```

The benchmark measures precision, recall, and F1 score for entity extraction against annotated clinical notes in `data/gold_standard.json`.

## Table Extraction

The app uses pdfplumber to detect and extract structured tables from healthcare PDFs. Extracted tables are displayed in the **Tables** tab and output as structured JSON:

```json
{
  "test_name": "Hemoglobin",
  "value": "13.4",
  "unit": "g/dL",
  "reference_range": "12-16"
}
```

Features:
- Multi-page PDF support
- Flexible header recognition (Test Name, Result, Value, Units, Reference Range, etc.)
- Handles missing cells and headerless tables
- Visible in the Streamlit UI and accessible programmatically

## HIPAA-Aware Design

The app includes HIPAA-aware safeguards, but it is not a legal certification of HIPAA compliance.

Implemented in this demo:

- Common PHI redaction for emails, phone numbers, SSNs, MRNs, dates, and street addresses.
- Session-local document processing in Streamlit.
- No database persistence.
- No cloud LLM calls.
- Hashed document references for audit previews.
- Clear warning when privacy mode is disabled.

For real clinical deployment, HIPAA compliance would also require legal review, encrypted infrastructure, access controls, audit log retention, vendor Business Associate Agreements, security risk assessment, monitoring, and incident response processes.

## Tech Stack

| Area | Tool |
| --- | --- |
| UI | Streamlit |
| PDF parsing | PyMuPDF |
| OCR fallback | Tesseract + pytesseract |
| Table extraction | pdfplumber |
| NLP | spaCy + custom rules |
| Graph reasoning | NetworkX |
| Retrieval | Text chunking + local keyword scoring |
| Evaluation | Custom benchmark harness (P/R/F1) |
| Tests | pytest |

## How The Pipeline Works

1. The user uploads a PDF or loads the sample note.
2. The app extracts text directly from the PDF. If a page has little text, OCR is used.
3. Tables are extracted from the PDF using pdfplumber and displayed in the Tables tab.
4. Privacy mode optionally redacts common PHI before downstream analysis.
5. The NLP layer extracts medical entities and lab values.
6. The graph layer connects entities that co-occur in the same sentence.
7. The question-answering tab retrieves relevant chunks and graph context for an evidence-grounded answer.

## Run Tests

```bash
python -m pytest tests/ -v
```

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `ModuleNotFoundError: No module named 'fitz'` | Run `pip install PyMuPDF` |
| `TesseractNotFoundError` | Install Tesseract OCR from [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki) or upload a digital PDF |
| `OSError: en_core_web_sm not found` | The app falls back to a blank spaCy pipeline automatically, or run `python -m spacy download en_core_web_sm` for better detection |
| No tables extracted | Upload a PDF that contains structured tables (e.g., lab results with rows and columns) |
| Evaluation shows low recall | Some entities in the gold standard test harder entity types. Install `en_core_web_sm` for improved recall |

## Resume Talking Points

- Built an end-to-end healthcare document AI analyzer with OCR, NLP, retrieval, table extraction, and graph-based relationship extraction.
- Added HIPAA-aware PHI masking and audit-safe document references.
- Implemented an NER evaluation harness measuring precision, recall, and F1 against annotated clinical datasets.
- Integrated pdfplumber for structured table extraction from lab reports into JSON.
- Designed a Streamlit interface for fast demoability and clear model/pipeline inspection.
- Wrote tests for graph retrieval, privacy utilities, table parsing, and evaluation metrics.

## License

MIT License. See [LICENSE](LICENSE).
