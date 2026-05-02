# Healthcare AI Analyzer

A clean Streamlit application for analyzing healthcare PDFs with OCR, medical entity extraction, lightweight graph reasoning, evidence-based question answering, and HIPAA-aware privacy controls.

This version is intentionally simple: no React frontend, no MongoDB, no cloud services, and no API keys required for the demo. It is designed to be easy for recruiters, professors, and interviewers to run.

## Highlights

- Upload a medical PDF or use the built-in sample clinical note.
- Extract text from digital PDFs and scanned PDFs using PyMuPDF and Tesseract OCR.
- Detect medical entities such as conditions, medications, lab tests, and lab values.
- Build a small relationship graph from entities that appear together in clinical sentences.
- Ask questions and retrieve the most relevant document evidence.
- Enable HIPAA-aware privacy mode to mask common PHI patterns before analysis.
- Preview an audit event with a hashed document reference instead of raw patient data.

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
│       └── privacy.py            # PHI redaction and audit helpers
├── tests/
│   ├── test_pipeline.py
│   └── test_privacy.py
├── sample_report.pdf
├── streamlit_app.py
├── requirements.txt
└── README.md
```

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
| NLP | spaCy + custom rules |
| Graph reasoning | NetworkX |
| Retrieval | LangChain text splitter + local keyword scoring |
| Tests | pytest |

## How The Pipeline Works

1. The user uploads a PDF or loads the sample note.
2. The app extracts text directly from the PDF. If a page has little text, OCR is used.
3. Privacy mode optionally redacts common PHI before downstream analysis.
4. The NLP layer extracts medical entities and lab values.
5. The graph layer connects entities that co-occur in the same sentence.
6. The question-answering tab retrieves relevant chunks and gives an evidence-grounded answer.

## Run Tests

```bash
pytest
```

## Resume Talking Points

- Built an end-to-end healthcare document AI analyzer with OCR, NLP, retrieval, and graph-based relationship extraction.
- Added HIPAA-aware PHI masking and audit-safe document references.
- Designed a Streamlit interface for fast demoability and clear model/pipeline inspection.
- Wrote tests for graph retrieval and privacy utilities.

## License

MIT License. See [LICENSE](LICENSE).
