from __future__ import annotations

import re
import tempfile
from collections import Counter
from pathlib import Path

import streamlit as st

from app.services.graph_service import build_graph_from_text, get_graph_context
from app.services.ner_service import extract_medical_entities
from app.services.ocr_service import extract_text_from_pdf
from app.services.privacy import HIPAA_SAFEGUARDS, build_audit_event, compliance_score, redact_phi
from app.services.table_service import extract_tables_from_bytes


SAMPLE_TEXT = """
Patient: Maria Gomez
MRN: HX-449201
DOB: 04/18/1978
Phone: 415-555-0198

Clinical summary:
The patient has type 2 diabetes and hypertension. HbA1c is 8.4%.
Current medications include metformin 500 mg twice daily and atorvastatin 20 mg daily.
Blood pressure was 146/92. Creatinine is 1.1 mg/dL.

Plan:
Continue metformin, reinforce lifestyle changes, repeat HbA1c in 3 months, and monitor renal function.
"""


def configure_page() -> None:
    st.set_page_config(
        page_title="Healthcare AI Analyzer",
        page_icon="H",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        :root {
            --ink: #102033;
            --muted: #526276;
            --line: #d6dde8;
            --surface: #ffffff;
            --accent: #0f766e;
            --accent-2: #b45309;
            --bg: #f4f7fb;
            --sidebar: #102033;
            --sidebar-muted: #c7d2df;
        }
        .stApp {
            background: var(--bg);
            color: var(--ink);
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        [data-testid="stToolbar"] {
            color: var(--ink);
        }
        [data-testid="stSidebar"] {
            background: var(--sidebar);
            border-right: 1px solid rgba(255, 255, 255, .08);
        }
        [data-testid="stSidebar"] * {
            color: #ffffff !important;
        }
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {
            color: var(--sidebar-muted) !important;
        }
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #ffffff !important;
            font-weight: 750;
        }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] {
            background: rgba(255, 255, 255, .07);
            border: 1px solid rgba(255, 255, 255, .14);
            border-radius: 8px;
            padding: 10px;
        }
        [data-testid="stSidebar"] button {
            background: #ffffff !important;
            color: var(--ink) !important;
            border: 0 !important;
            font-weight: 700 !important;
        }
        [data-testid="stSidebar"] hr {
            border-color: rgba(255, 255, 255, .18);
        }
        .main .block-container {
            padding-top: 1rem;
            padding-bottom: 2.5rem;
            max-width: 1280px;
        }
        .hero {
            border: 1px solid var(--line);
            background: var(--surface);
            border-radius: 8px;
            padding: 26px 30px;
            margin: 8px 0 18px 0;
            box-shadow: 0 12px 28px rgba(16, 32, 51, .05);
        }
        .hero h1 {
            margin: 0 0 10px 0;
            font-size: clamp(2rem, 3vw, 2.65rem);
            line-height: 1.08;
            letter-spacing: 0;
            color: var(--ink);
        }
        .hero p {
            color: var(--muted);
            margin: 0;
            font-size: 1.04rem;
            line-height: 1.6;
            max-width: 980px;
        }
        .status-card {
            border: 1px solid var(--line);
            background: var(--surface);
            border-radius: 8px;
            padding: 18px 20px;
            min-height: 126px;
            box-shadow: 0 10px 22px rgba(16, 32, 51, .045);
            overflow: hidden;
        }
        .status-card span {
            color: var(--muted);
            display: block;
            font-size: .78rem;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: .08em;
            font-weight: 750;
        }
        .status-card strong {
            display: block;
            color: var(--ink);
            font-size: clamp(1.35rem, 2vw, 1.8rem);
            line-height: 1.15;
            overflow-wrap: anywhere;
            word-break: break-word;
        }
        .status-card p {
            color: var(--muted);
            margin: 10px 0 0 0;
            line-height: 1.45;
            font-size: .95rem;
        }
        .pill {
            display: inline-block;
            border: 1px solid #b7d6d2;
            color: #0f766e;
            background: #e8f5f3;
            border-radius: 8px;
            padding: 7px 10px;
            margin: 4px 6px 4px 0;
            font-size: .86rem;
            font-weight: 650;
            overflow-wrap: anywhere;
        }
        .warning-box {
            border-left: 4px solid var(--accent-2);
            background: #fff8ed;
            padding: 12px 14px;
            color: #4f3420;
            margin-bottom: 14px;
        }
        h2, h3 {
            color: var(--ink);
            letter-spacing: 0;
        }
        div[data-testid="stTabs"] button {
            color: var(--muted) !important;
            font-weight: 700;
        }
        div[data-testid="stTabs"] button[aria-selected="true"] {
            color: var(--accent) !important;
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--line);
            border-radius: 8px;
            overflow: hidden;
        }
        code {
            color: #075f56 !important;
            background: #e7f4f2 !important;
            border: 1px solid #c5e2de;
            border-radius: 6px;
            padding: 3px 7px !important;
            font-weight: 750;
        }
        .stTextInput input,
        textarea {
            color: var(--ink) !important;
            background: #ffffff !important;
            border: 1px solid var(--line) !important;
        }
        textarea { border-radius: 8px !important; }
        @media (max-width: 900px) {
            .main .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
            .hero {
                padding: 22px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def read_uploaded_pdf(uploaded_file) -> tuple[str, dict]:
    suffix = Path(uploaded_file.name).suffix or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(uploaded_file.getbuffer())
        temp_path = temp_file.name
    try:
        result = extract_text_from_pdf(temp_path)
    finally:
        Path(temp_path).unlink(missing_ok=True)
    return result["text"], result


def score_chunks(question: str, chunks: list[str], top_k: int) -> list[dict]:
    query_terms = [re.sub(r"[^\w]", "", term.lower()) for term in question.split() if len(term) > 2]
    scored = []
    for index, chunk in enumerate(chunks):
        lowered = chunk.lower()
        score = sum(lowered.count(term) for term in query_terms)
        if score:
            scored.append({"rank": index + 1, "score": score, "text": chunk})
    if not scored:
        scored = [{"rank": index + 1, "score": 0, "text": chunk} for index, chunk in enumerate(chunks[:top_k])]
    return sorted(scored, key=lambda item: item["score"], reverse=True)[:top_k]


def split_demo_text(text: str) -> list[str]:
    clean_text = " ".join(text.split())
    chunk_size = 900
    overlap = 120
    chunks: list[str] = []
    start = 0

    while start < len(clean_text):
        end = min(start + chunk_size, len(clean_text))
        if end < len(clean_text):
            sentence_end = clean_text.rfind(". ", start, end)
            if sentence_end > start + 250:
                end = sentence_end + 1
        chunk = clean_text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(clean_text):
            break
        start = max(end - overlap, 0)

    return chunks or [clean_text]


def extractive_answer(question: str, evidence: list[dict]) -> str:
    if not evidence:
        return "I could not find matching evidence in the uploaded document."
    first = evidence[0]["text"].strip().replace("\n", " ")
    if len(first) > 520:
        first = f"{first[:520].rsplit(' ', 1)[0]}..."
    return (
        "Based on the retrieved document evidence, the most relevant passage says: "
        f"{first}\n\n"
        "This demo uses local extractive retrieval. The production backend can route the same evidence into an LLM answer chain."
    )


def render_metric(label: str, value: str, help_text: str) -> None:
    st.markdown(
        f"""
        <div class="status-card">
            <span>{label}</span>
            <strong>{value}</strong>
            <p>{help_text}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def compact_name(name: str, limit: int = 28) -> str:
    if len(name) <= limit:
        return name
    stem = Path(name).stem
    suffix = Path(name).suffix
    shortened = stem[: max(limit - len(suffix) - 3, 8)].rstrip("_-. ")
    return f"{shortened}...{suffix}"


def main() -> None:
    configure_page()

    st.markdown(
        """
        <div class="hero">
            <h1>Healthcare AI Analyzer</h1>
            <p>
                Upload a clinical PDF, redact common PHI, extract medical entities, build a lightweight relationship graph,
                and ask evidence-grounded questions. This local demo is designed for portfolio review without requiring cloud keys.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.subheader("Demo controls")
        privacy_mode = st.toggle("HIPAA-aware privacy mode", value=True)
        top_k = st.slider("Evidence chunks", min_value=1, max_value=6, value=3)
        st.divider()
        uploaded_file = st.file_uploader("Upload a healthcare PDF", type=["pdf"])
        use_sample = st.button("Load sample clinical note", use_container_width=True)
        st.caption("Uploaded files are processed in memory for this Streamlit session.")

    if "raw_text" not in st.session_state or use_sample:
        st.session_state.raw_text = SAMPLE_TEXT.strip()
        st.session_state.filename = "sample_clinical_note.txt"
        st.session_state.extraction = {"pages": 1, "method": "sample"}

    if uploaded_file is not None:
        # Cache extraction results to avoid re-processing on every Streamlit rerun
        file_id = f"{uploaded_file.name}_{uploaded_file.size}"
        if st.session_state.get("_uploaded_file_id") != file_id:
            with st.spinner("Extracting PDF text..."):
                try:
                    text, extraction = read_uploaded_pdf(uploaded_file)
                except RuntimeError as error:
                    st.error(str(error))
                    st.stop()
            st.session_state.raw_text = text or "No extractable text was found in this PDF."
            st.session_state.filename = uploaded_file.name
            st.session_state.extraction = extraction
            # Extract tables from uploaded PDF bytes
            try:
                st.session_state.tables = extract_tables_from_bytes(uploaded_file.getvalue())
            except Exception:
                st.session_state.tables = []
            st.session_state["_uploaded_file_id"] = file_id

    raw_text = st.session_state.raw_text
    filename = st.session_state.filename
    redacted_text, redaction_counts = redact_phi(raw_text)
    analysis_text = redacted_text if privacy_mode else raw_text
    chunks = split_demo_text(analysis_text)
    entities = extract_medical_entities(analysis_text)
    graph = build_graph_from_text(analysis_text, filename)
    score = compliance_score(redaction_counts, privacy_mode)
    audit_event = build_audit_event(
        action="document_analysis",
        filename=filename,
        text=analysis_text,
        metadata={"privacy_mode": privacy_mode, "chunks": len(chunks)},
    )

    if not privacy_mode:
        st.markdown(
            """
            <div class="warning-box">
                Privacy mode is off. For real healthcare data, enable redaction and deploy with formal HIPAA controls,
                access policies, encryption, audit logs, and a Business Associate Agreement where required.
            </div>
            """,
            unsafe_allow_html=True,
        )

    metric_cols = st.columns(4)
    with metric_cols[0]:
        render_metric("Document", compact_name(filename), f"{st.session_state.extraction.get('pages', 1)} page(s)")
    with metric_cols[1]:
        render_metric("PHI findings", str(score["phi_findings"]), "Masked when privacy mode is on")
    with metric_cols[2]:
        render_metric("Entities", str(len(entities)), "Clinical terms and lab values")
    with metric_cols[3]:
        render_metric("Graph", f"{graph['nodes_added']} / {graph['edges_added']}", "Nodes / relationships")

    tab_analyze, tab_ask, tab_tables, tab_privacy, tab_raw = st.tabs(
        ["Analyze", "Ask", "Tables", "HIPAA Readiness", "Document Text"]
    )

    with tab_analyze:
        left, right = st.columns([1.1, 0.9])
        with left:
            st.subheader("Medical entities")
            if entities:
                counts = Counter(entity["label"] for entity in entities)
                st.write(" ".join(f"`{label}: {count}`" for label, count in counts.items()))
                st.dataframe(
                    [
                        {"Entity": entity["text"], "Type": entity["label"], "Start": entity["start"], "End": entity["end"]}
                        for entity in entities[:80]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No medical entities were detected in the current text.")
        with right:
            st.subheader("Relationship graph")
            st.write(
                f"The graph builder found {graph['nodes_added']} clinical nodes and {graph['edges_added']} co-occurrence edges."
            )
            for edge in graph["graph"]["edges"][:10]:
                st.markdown(
                    f"<span class='pill'>{edge['source']} -> {edge['target']}</span>",
                    unsafe_allow_html=True,
                )

    with tab_ask:
        st.subheader("Evidence-grounded question answering")
        question = st.text_input(
            "Question",
            value="What medications and lab values are mentioned for diabetes?",
            label_visibility="collapsed",
        )
        evidence = score_chunks(question, chunks, top_k=top_k)

        # Use graph context to enrich the answer
        graph_docs = [{"graph": graph["graph"]}]
        graph_ctx = get_graph_context(question, graph_docs)

        st.markdown("**Answer**")
        st.write(extractive_answer(question, evidence))

        if graph_ctx["context"]:
            st.markdown("**Graph-derived context**")
            st.caption(
                f"Found {len(graph_ctx['entities_found'])} related entities "
                f"via {len(graph_ctx['sources'])} relationship(s)."
            )
            st.text(graph_ctx["context"])

        st.markdown("**Retrieved evidence**")
        for item in evidence:
            with st.expander(f"Chunk {item['rank']} - score {item['score']}", expanded=item["rank"] == 1):
                st.write(item["text"])

    with tab_tables:
        st.subheader("Extracted tables")
        tables = st.session_state.get("tables") or extraction.get("tables", [])
        if tables:
            st.dataframe(tables, use_container_width=True, hide_index=True)
            st.markdown("**Structured JSON**")
            st.json(tables)
        else:
            st.info("No tables were detected in this document. Upload a PDF containing lab result tables to see structured extraction.")

    with tab_privacy:
        st.subheader("HIPAA-aware safeguards")
        st.caption("This is a readiness layer, not a legal certification of HIPAA compliance.")
        st.progress(score["enabled_controls"] / score["total_controls"])
        st.write(f"{score['enabled_controls']} of {score['total_controls']} demo safeguards are active or documented.")
        st.dataframe(HIPAA_SAFEGUARDS, use_container_width=True, hide_index=True)
        st.markdown("**Redaction summary**")
        st.json(redaction_counts or {"status": "No common PHI patterns detected"})
        st.markdown("**Audit event preview**")
        st.json(audit_event)

    with tab_raw:
        st.subheader("Document text")
        st.caption("Privacy mode changes what is shown and used for retrieval.")
        st.text_area("Extracted text", value=analysis_text, height=420, label_visibility="collapsed")


if __name__ == "__main__":
    main()
