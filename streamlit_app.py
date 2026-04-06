import streamlit as st
import requests
import json
import time

# ── Page config ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Healthcare AI Analyzer",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .main-header h1 { color: #58a6ff; font-size: 2.2rem; margin: 0; }
    .main-header p  { color: #8b949e; margin: 0.5rem 0 0; }

    .tool-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        margin-right: 6px;
    }
    .badge-summary  { background: #0f6e56; color: #9fe1cb; }
    .badge-graph    { background: #854f0b; color: #fac775; }
    .badge-direct   { background: #185fa5; color: #b5d4f4; }

    .answer-box {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1.25rem;
        margin: 1rem 0;
    }
    .answer-text { color: #e6edf3; font-size: 16px; line-height: 1.7; }

    .source-item {
        background: #1c2128;
        border-left: 3px solid #58a6ff;
        padding: 8px 12px;
        margin: 6px 0;
        border-radius: 0 6px 6px 0;
        font-size: 13px;
        color: #8b949e;
        font-family: monospace;
    }
    .graph-entity {
        display: inline-block;
        background: #1f2937;
        border: 1px solid #374151;
        color: #fca757;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 12px;
        margin: 3px;
    }
    .stat-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .stat-num  { font-size: 2rem; font-weight: 700; color: #58a6ff; }
    .stat-label{ font-size: 12px; color: #8b949e; margin-top: 4px; }

    .stButton>button {
        background: #238636;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        width: 100%;
    }
    .stButton>button:hover { background: #2ea043; }

    div[data-testid="stFileUploader"] {
        border: 2px dashed #30363d;
        border-radius: 10px;
        padding: 1rem;
    }
</style>
""", unsafe_allow_html=True)

import os
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8080")

# ── Session state ─────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "uploaded_docs" not in st.session_state:
    st.session_state.uploaded_docs = []

# ── Helper functions ──────────────────────────────────────────────
def check_server():
    try:
        r = requests.get(f"{API_BASE}/", timeout=3)
        return r.status_code == 200
    except:
        return False

def get_stats():
    try:
        docs = requests.get(f"{API_BASE}/documents", timeout=3).json()
        graph = requests.get(f"{API_BASE}/graph", timeout=3).json()
        return docs, graph
    except:
        return {}, {}

def upload_pdf(file):
    try:
        files = {"file": (file.name, file.getvalue(), "application/pdf")}
        r = requests.post(f"{API_BASE}/upload", files=files, timeout=60)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def ask_question(question, top_k=3, use_llm_routing=False):
    try:
        payload = {
            "question": question,
            "top_k": top_k,
            "use_llm_routing": use_llm_routing
        }
        r = requests.post(f"{API_BASE}/ask", json=payload, timeout=60)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def tool_badge(tool_name):
    badges = {
        "summarise_document": ("SUMMARY", "badge-summary"),
        "graph_query":        ("GRAPH RAG", "badge-graph"),
        "direct_qa":          ("DIRECT QA", "badge-direct"),
    }
    label, css = badges.get(tool_name, ("UNKNOWN", "badge-direct"))
    return f'<span class="tool-badge {css}">{label}</span>'

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🏥 Healthcare AI Analyzer</h1>
    <p>Upload medical PDFs · Ask questions · Graph RAG + MCP powered</p>
</div>
""", unsafe_allow_html=True)

# ── Server status ─────────────────────────────────────────────────
server_ok = check_server()
if server_ok:
    st.success("✅ Server connected — http://localhost:8080")
else:
    st.error("❌ Server not reachable. Run: `uvicorn app.main:app --port 8080`")
    st.stop()

# ── Sidebar ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📊 System Status")

    docs_stats, graph_stats = get_stats()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-num">{docs_stats.get('total_chunks', 0)}</div>
            <div class="stat-label">Chunks indexed</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-num">{graph_stats.get('nodes', 0)}</div>
            <div class="stat-label">Graph nodes</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="stat-card" style="margin-top:8px">
        <div class="stat-num">{graph_stats.get('edges', 0)}</div>
        <div class="stat-label">Graph relationships</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ⚙️ Query Settings")
    top_k = st.slider("Chunks to retrieve (top-k)", 1, 10, 3)
    use_llm = st.toggle("Use LLM routing (slower, smarter)", value=False)

    st.markdown("---")
    st.markdown("### 🛠 MCP Tools")
    st.markdown("""
    <div style='font-size:13px;color:#8b949e;line-height:1.8'>
    <span class="tool-badge badge-summary">SUMMARY</span> Overview requests<br>
    <span class="tool-badge badge-graph">GRAPH RAG</span> Relationship queries<br>
    <span class="tool-badge badge-direct">DIRECT QA</span> Specific facts
    </div>""", unsafe_allow_html=True)

    if st.session_state.uploaded_docs:
        st.markdown("---")
        st.markdown("### 📄 Uploaded Documents")
        for doc in st.session_state.uploaded_docs:
            st.markdown(f"• {doc}")

# ── Main tabs ─────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["💬 Ask Questions", "📤 Upload Documents", "🕸 Knowledge Graph"])

# ─── TAB 1: Ask Questions ─────────────────────────────────────────
with tab1:
    st.markdown("### Ask anything about your medical documents")

    # Quick question buttons
    st.markdown("**Quick questions:**")
    qcols = st.columns(3)
    quick_qs = [
        "Give me a summary of this document",
        "What is the relationship between diagnosis and medications?",
        "What is the patient HbA1c level?",
        "What medications is the patient taking?",
        "What are the key findings?",
        "What connects creatinine to the diagnosis?",
    ]
    quick_clicked = None
    for i, q in enumerate(quick_qs):
        with qcols[i % 3]:
            if st.button(q[:40] + "..." if len(q) > 40 else q, key=f"quick_{i}"):
                quick_clicked = q

    st.markdown("---")

    # Chat input
    user_input = st.chat_input("Type your question here...")
    if quick_clicked:
        user_input = quick_clicked

    # Display chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                data = msg["data"]
                tool = data.get("tool_used", "direct_qa")
                st.markdown(tool_badge(tool), unsafe_allow_html=True)
                st.markdown(f"""
                <div class="answer-box">
                    <div class="answer-text">{data.get('answer', '')}</div>
                </div>""", unsafe_allow_html=True)

                if data.get("sources"):
                    with st.expander("📎 Sources"):
                        for src in data["sources"]:
                            st.markdown(f'<div class="source-item">{src}</div>',
                                       unsafe_allow_html=True)

                if data.get("graph_entities"):
                    with st.expander("🕸 Graph entities used"):
                        entities_html = "".join(
                            f'<span class="graph-entity">{e}</span>'
                            for e in data["graph_entities"]
                        )
                        st.markdown(entities_html, unsafe_allow_html=True)

    # Process new question
    if user_input:
        st.session_state.chat_history.append(
            {"role": "user", "content": user_input}
        )
        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                start = time.time()
                result = ask_question(user_input, top_k=top_k,
                                     use_llm_routing=use_llm)
                elapsed = time.time() - start

            if "error" in result:
                st.error(f"Error: {result['error']}")
            else:
                tool = result.get("tool_used", "direct_qa")
                st.markdown(tool_badge(tool), unsafe_allow_html=True)
                st.caption(f"⏱ {elapsed:.1f}s · routed to: {tool}")

                st.markdown(f"""
                <div class="answer-box">
                    <div class="answer-text">{result.get('answer', '')}</div>
                </div>""", unsafe_allow_html=True)

                if result.get("sources"):
                    with st.expander("📎 Sources"):
                        for src in result["sources"]:
                            st.markdown(f'<div class="source-item">{src}</div>',
                                       unsafe_allow_html=True)

                if result.get("graph_entities"):
                    with st.expander("🕸 Graph entities used"):
                        entities_html = "".join(
                            f'<span class="graph-entity">{e}</span>'
                            for e in result["graph_entities"]
                        )
                        st.markdown(entities_html, unsafe_allow_html=True)

                st.session_state.chat_history.append(
                    {"role": "assistant", "data": result}
                )

        if st.button("🗑 Clear chat history"):
            st.session_state.chat_history = []
            st.rerun()

# ─── TAB 2: Upload Documents ──────────────────────────────────────
with tab2:
    st.markdown("### Upload Medical PDF Documents")
    st.info("Supported: Lab reports, discharge summaries, prescription records, radiology reports")

    uploaded_files = st.file_uploader(
        "Drop PDF files here",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:
        if st.button("🚀 Process All Documents", key="process_btn"):
            progress = st.progress(0)
            results_container = st.container()

            for i, file in enumerate(uploaded_files):
                with results_container:
                    with st.spinner(f"Processing {file.name}..."):
                        result = upload_pdf(file)

                    if "error" in result:
                        st.error(f"❌ {file.name}: {result['error']}")
                    else:
                        st.success(f"✅ **{file.name}** processed successfully")
                        col1, col2, col3, col4 = st.columns(4)
                        col1.metric("Pages", result.get("pages", 0))
                        col2.metric("Entities", result.get("entities_found", 0))
                        col3.metric("Graph nodes", result.get("graph_nodes", 0))
                        col4.metric("Graph edges", result.get("graph_edges", 0))
                        st.caption(result.get("message", ""))

                        if file.name not in st.session_state.uploaded_docs:
                            st.session_state.uploaded_docs.append(file.name)

                progress.progress((i + 1) / len(uploaded_files))

            st.balloons()
            st.success("All documents processed! Switch to the Ask Questions tab.")

# ─── TAB 3: Knowledge Graph ───────────────────────────────────────
with tab3:
    st.markdown("### Knowledge Graph Explorer")
    st.info("The knowledge graph captures relationships between medical entities across all uploaded documents.")

    col1, col2, col3 = st.columns(3)

    if graph_stats:
        col1.metric("Total Nodes", graph_stats.get("nodes", 0))
        col2.metric("Total Edges", graph_stats.get("edges", 0))
        col3.metric("Avg connections",
                    round(graph_stats.get("edges", 0) /
                          max(graph_stats.get("nodes", 1), 1), 1))

    st.markdown("---")
    st.markdown("#### Sample Graph Nodes")
    node_list = graph_stats.get("node_list", [])
    if node_list:
        entities_html = "".join(
            f'<span class="graph-entity">{n}</span>'
            for n in node_list
        )
        st.markdown(entities_html, unsafe_allow_html=True)
    else:
        st.warning("No nodes yet. Upload a document first.")

    st.markdown("---")
    st.markdown("#### How Graph RAG Works")
    st.markdown("""
    1. **Entity extraction** — spaCy identifies named entities in each sentence
    2. **Node creation** — each unique entity becomes a graph node
    3. **Edge creation** — entities co-occurring in the same sentence are connected
    4. **Query** — your question is parsed for entities, graph is traversed up to 2 hops
    5. **Context** — found relationships are formatted as natural language context for the LLM
    """)

    st.markdown("#### Example Relationship Query")
    st.code("""
Question: "What is the relationship between diagnosis and medications?"

Graph traversal finds:
  Type 2 Diabetes --co_occurs_with--> Metformin
  Metformin --co_occurs_with--> 500mg
  HbA1c --co_occurs_with--> 7.8%

LLM receives this as context and generates answer.
    """)

    if st.button("🔄 Refresh Graph Stats"):
        st.rerun()