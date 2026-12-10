import streamlit as st
from pathlib import Path
from config import (
    GEMINI_API_KEY,
    DATA_DIR,
    CHAT_MODEL,
    EMBEDDING_MODEL,
    TOP_K,
)
from ingest import ingest_documents, get_collection
from rag import ask_question

st.set_page_config(
    page_title="HR Policy RAG Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS Styling ---
st.markdown(
    """
    <style>
    /* Tighten main container top padding */
    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 3rem;
        max-width: 960px;
    }

    /* Hero Header Card */
    .hero-banner {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 60%, #0EA5E9 100%);
        padding: 1.6rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(37, 99, 235, 0.18);
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .hero-banner p {
        margin: 0.4rem 0 0 0;
        font-size: 0.98rem;
        color: rgba(255, 255, 255, 0.88);
    }

    /* Chat Message Containers */
    [data-testid="stChatMessage"] {
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
        border: 1px solid rgba(148, 163, 184, 0.22);
    }

    /* Source Snippet Cards */
    .source-card {
        background: rgba(148, 163, 184, 0.08);
        border-left: 3px solid #2563EB;
        padding: 0.75rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.65rem;
        font-size: 0.9rem;
    }
    .source-meta {
        font-size: 0.8rem;
        font-weight: 600;
        color: #2563EB;
        margin-bottom: 0.3rem;
    }

    /* Sidebar Model Pills */
    .model-badge {
        display: inline-block;
        background: rgba(37, 99, 235, 0.12);
        color: #3B82F6;
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 0.78rem;
        font-family: monospace;
        margin-bottom: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Hero Header ---
st.markdown(
    """
    <div class="hero-banner">
        <h1>📘 HR Policy Assistant</h1>
        <p>Instant, source-grounded answers on leave, payroll, remote work, and company benefits.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def render_sources(chunks: list):
    """Render retrieved chunks as styled cards inside an expander."""
    if not chunks:
        return
    with st.expander(f"📄 View {len(chunks)} retrieved policy sources"):
        for src in chunks:
            similarity = max(0.0, (1 - src["distance"]) * 100)
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-meta">
                        {src['source']} &nbsp;·&nbsp; Chunk #{src['chunk']} &nbsp;·&nbsp; Relevance: {similarity:.1f}%
                    </div>
                    <div>{src['text']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# --- Sidebar ---
with st.sidebar:
    st.subheader("⚙️ Knowledge Base")

    if not GEMINI_API_KEY:
        st.error("`GEMINI_API_KEY` missing in `.env`.")

    st.markdown(
        f"""
        **Active Stack**  
        <span class="model-badge">LLM: {CHAT_MODEL}</span><br>
        <span class="model-badge">Embed: {EMBEDDING_MODEL}</span><br>
        <span class="model-badge">DB: ChromaDB</span>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    folder = Path(DATA_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    st.caption(f"📁 Drop PDF, DOCX, TXT, or MD files into `{DATA_DIR}/`")

    col1, col2 = st.columns([1.4, 1])
    with col1:
        reindex = st.button("🔄 Re-index", use_container_width=True, type="primary")
    with col2:
        clear_chat = st.button("🗑️ Clear", use_container_width=True)

    if clear_chat:
        st.session_state.messages = []
        st.rerun()

    if reindex:
        with st.spinner("Indexing policies..."):
            try:
                result = ingest_documents()
                st.toast(f"Indexed {result['chunks']} chunks from {result['files']} files!", icon="✅")
            except Exception as exc:
                st.error(f"Indexing failed: {exc}")

    try:
        count = get_collection().count()
    except Exception:
        count = 0

    st.metric("Indexed Policy Chunks", count)
    top_k = st.slider("Context Chunks (Top-K)", min_value=1, max_value=10, value=TOP_K)

# --- Session State & Starter Prompts ---
if "messages" not in st.session_state:
    st.session_state.messages = []

selected_prompt = None
if not st.session_state.messages:
    st.markdown("#### Suggested questions")
    starters = [
        "How many annual leave days do employees receive?",
        "What is the work-from-home policy?",
        "When is monthly salary paid?",
        "What documents are needed for expense reimbursement?",
    ]
    cols = st.columns(2)
    for idx, text in enumerate(starters):
        if cols[idx % 2].button(f"💬 {text}", key=f"starter_{idx}", use_container_width=True):
            selected_prompt = text

# --- Render Chat History ---
for message in st.session_state.messages:
    avatar = ":material/person:" if message["role"] == "user" else ":material/smart_toy:"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            render_sources(message.get("sources", []))

# --- Handle Input ---
user_input = st.chat_input("Ask a question about HR policies...")
question = selected_prompt or user_input

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(question)

    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        with st.status("Searching HR policy handbook...", expanded=False) as status:
            try:
                answer, chunks = ask_question(question, top_k=top_k)
                status.update(label=f"Found {len(chunks)} relevant sections", state="complete")
            except Exception as exc:
                status.update(label="Search failed", state="error")
                answer = f"Something went wrong: {exc}"
                chunks = []

        st.markdown(answer)
        render_sources(chunks)
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": chunks,
        })