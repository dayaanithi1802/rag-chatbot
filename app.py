import streamlit as st
import os
import time
from dotenv import load_dotenv

load_dotenv()

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="DocMind — RAG Q&A",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&family=DM+Mono&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0D0D12;
    color: #E8E6E1;
}

.stApp {
    background: #0D0D12;
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer { visibility: hidden; }
header { visibility: visible; background: transparent !important; }
.block-container { padding: 2rem 2rem 4rem 2rem; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #111118;
    border-right: 1px solid #1E1E2A;
}
[data-testid="stSidebar"] .block-container {
    padding: 2rem 1.5rem;
}

/* ── Logo / brand ── */
.brand {
    font-family: 'DM Serif Display', serif;
    font-size: 1.9rem;
    color: #FFFFFF;
    letter-spacing: -0.5px;
    margin-bottom: 0.1rem;
}
.brand span { color: #5B8FFF; }
.brand-sub {
    font-size: 0.72rem;
    color: #555566;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 2rem;
    font-weight: 500;
}

/* ── Upload zone ── */
[data-testid="stFileUploader"] {
    border: 1.5px dashed #2A2A3A !important;
    border-radius: 12px !important;
    background: #13131C !important;
    padding: 1rem !important;
    transition: border-color 0.2s;
}
[data-testid="stFileUploader"]:hover {
    border-color: #5B8FFF !important;
}
[data-testid="stFileUploader"] label {
    color: #888899 !important;
    font-size: 0.82rem !important;
}

/* ── Buttons ── */
.stButton > button {
    background: #5B8FFF !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.55rem 1.4rem !important;
    transition: all 0.2s !important;
    letter-spacing: 0.3px !important;
}
.stButton > button:hover {
    background: #3D6EE8 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(91,143,255,0.3) !important;
}

/* ── Text input ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #13131C !important;
    border: 1.5px solid #1E1E2A !important;
    border-radius: 10px !important;
    color: #E8E6E1 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.92rem !important;
    padding: 0.7rem 1rem !important;
    transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #5B8FFF !important;
    box-shadow: 0 0 0 3px rgba(91,143,255,0.12) !important;
}

/* ── Status / info boxes ── */
.status-box {
    background: #13131C;
    border: 1px solid #1E1E2A;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin: 0.6rem 0;
    font-size: 0.85rem;
    color: #AAAACC;
}
.status-ready {
    border-left: 3px solid #22C55E;
    color: #86EFAC;
    background: #0A1A0F;
}
.status-info {
    border-left: 3px solid #5B8FFF;
    background: #0A0F1E;
    color: #93C5FD;
}

/* ── Chat messages ── */
.chat-container {
    display: flex;
    flex-direction: column;
    gap: 1.2rem;
    margin-top: 1.5rem;
}

.msg-user {
    display: flex;
    justify-content: flex-end;
}
.msg-user .bubble {
    background: #1A2540;
    border: 1px solid #253560;
    border-radius: 16px 16px 4px 16px;
    padding: 0.9rem 1.2rem;
    max-width: 75%;
    font-size: 0.92rem;
    color: #C7D9FF;
    line-height: 1.6;
}

.msg-ai {
    display: flex;
    justify-content: flex-start;
    gap: 0.8rem;
    align-items: flex-start;
}
.ai-avatar {
    width: 34px;
    height: 34px;
    background: linear-gradient(135deg, #5B8FFF, #A78BFA);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
    margin-top: 2px;
}
.msg-ai .bubble {
    background: #13131C;
    border: 1px solid #1E1E2A;
    border-radius: 4px 16px 16px 16px;
    padding: 1rem 1.3rem;
    max-width: 78%;
    font-size: 0.92rem;
    color: #D4D2CC;
    line-height: 1.7;
}

/* ── Source chunks ── */
.source-block {
    background: #0D0D12;
    border: 1px solid #1A1A28;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    color: #666677;
    margin-top: 0.4rem;
    line-height: 1.6;
}
.source-label {
    font-size: 0.7rem;
    color: #5B8FFF;
    text-transform: uppercase;
    letter-spacing: 2px;
    font-weight: 600;
    margin-bottom: 0.4rem;
}

/* ── Hero area ── */
.hero {
    text-align: center;
    padding: 4rem 2rem 2rem;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: clamp(2.2rem, 5vw, 3.5rem);
    color: #FFFFFF;
    line-height: 1.15;
    margin-bottom: 1rem;
}
.hero-title em { color: #5B8FFF; font-style: italic; }
.hero-sub {
    font-size: 1rem;
    color: #666677;
    max-width: 480px;
    margin: 0 auto 2rem;
    line-height: 1.7;
}

/* ── Stats row ── */
.stat-row {
    display: flex;
    gap: 1rem;
    justify-content: center;
    flex-wrap: wrap;
    margin-bottom: 2rem;
}
.stat-pill {
    background: #13131C;
    border: 1px solid #1E1E2A;
    border-radius: 99px;
    padding: 0.4rem 1rem;
    font-size: 0.78rem;
    color: #888899;
}
.stat-pill b { color: #5B8FFF; }

/* ── Divider ── */
.divider {
    border: none;
    border-top: 1px solid #1A1A28;
    margin: 1.5rem 0;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
    background: #13131C !important;
    border: 1.5px solid #1E1E2A !important;
    border-radius: 10px !important;
    color: #E8E6E1 !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #5B8FFF !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #13131C;
    border: 1px solid #1E1E2A !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary {
    font-size: 0.82rem;
    color: #888899;
}

/* ── Section label ── */
.section-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 3px;
    color: #444455;
    font-weight: 600;
    margin-bottom: 0.6rem;
}

/* ── Chunk counter badge ── */
.badge {
    display: inline-block;
    background: #1A2540;
    color: #5B8FFF;
    border-radius: 6px;
    padding: 0.15rem 0.55rem;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}

</style>
""", unsafe_allow_html=True)


# ── Lazy imports (only when needed) ───────────────────────────
@st.cache_resource(show_spinner=False)
def load_embeddings():
    from langchain_community.embeddings import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def process_pdf(file_bytes):
    import tempfile, os
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import FAISS

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    loader = PyPDFLoader(tmp_path)
    docs = loader.load()
    os.unlink(tmp_path)

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=60)
    chunks = splitter.split_documents(docs)

    embeddings = load_embeddings()
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore, len(chunks), len(docs)


def get_answer(question, vectorstore, api_key, num_chunks=4):
    from groq import Groq

    docs = vectorstore.similarity_search(question, k=num_chunks)
    context = "\n\n---\n\n".join([d.page_content for d in docs])

    prompt = f"""You are a helpful assistant that answers questions strictly based on the provided document context.

Context from document:
{context}

Question: {question}

Instructions:
- Answer only using the context above.
- If the answer is not in the context, say "I couldn't find that in the document."
- Be clear, concise and helpful.
- Do not make up information.

Answer:"""

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=1024,
    )
    return response.choices[0].message.content, docs


# ── Session state init ─────────────────────────────────────────
if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "doc_meta" not in st.session_state:
    st.session_state.doc_meta = None


# ══════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown('<div class="brand">Doc<span>Mind</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">RAG · Powered by Groq</div>', unsafe_allow_html=True)

    # API Key
    st.markdown('<div class="section-label">Groq API Key</div>', unsafe_allow_html=True)
    api_key = st.text_input(
        "API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        placeholder="gsk_...",
        label_visibility="collapsed"
    )

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Upload
    st.markdown('<div class="section-label">Upload Document</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        label_visibility="collapsed",
        help="Upload any PDF to start asking questions"
    )

    if uploaded:
        if st.button("⚡  Process Document", use_container_width=True):
            with st.spinner("Reading and indexing..."):
                vs, n_chunks, n_pages = process_pdf(uploaded.read())
                st.session_state.vectorstore = vs
                st.session_state.doc_meta = {
                    "name": uploaded.name,
                    "chunks": n_chunks,
                    "pages": n_pages
                }
                st.session_state.chat_history = []
            st.rerun()

    # Doc status
    if st.session_state.doc_meta:
        m = st.session_state.doc_meta
        st.markdown(f"""
        <div class="status-box status-ready">
            ✓ &nbsp;<b>{m['name']}</b><br>
            <span style="opacity:0.7">{m['pages']} pages · {m['chunks']} chunks indexed</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Settings
    st.markdown('<div class="section-label">Settings</div>', unsafe_allow_html=True)
    num_chunks = st.slider("Chunks to retrieve", 2, 8, 4, help="More chunks = more context but slower")
    show_sources = st.toggle("Show source chunks", value=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Clear
    if st.button("🗑  Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    # Model info
    st.markdown("""
    <div class="status-box status-info">
        🤖 &nbsp;<b>LLM</b>: llama-3.3-70b-versatile<br>
        🔍 &nbsp;<b>Embed</b>: all-MiniLM-L6-v2<br>
        🗄️ &nbsp;<b>Vector DB</b>: FAISS
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# MAIN AREA
# ══════════════════════════════════════════════════════════════

# ── Hero (when no doc loaded) ──────────────────────────────────
if not st.session_state.vectorstore:
    st.markdown("""
    <div class="hero">
        <div class="hero-title">Ask anything about<br>your <em>documents</em></div>
        <div class="hero-sub">
            Upload a PDF, and start asking questions.<br>
            Powered by RAG — answers grounded in your actual document.
        </div>
        <div class="stat-row">
            <div class="stat-pill">⚡ <b>Groq</b> LPU Inference</div>
            <div class="stat-pill">🔍 Semantic Search</div>
            <div class="stat-pill">🧠 Llama 3.3 70B</div>
            <div class="stat-pill">📄 PDF Support</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="status-box" style="text-align:center; padding: 1.5rem;">
            <div style="font-size:1.8rem; margin-bottom:0.5rem">📄</div>
            <div style="font-weight:600; color:#D4D2CC; margin-bottom:0.3rem">Upload PDF</div>
            <div style="font-size:0.8rem; color:#555566">Upload any PDF from the sidebar to get started</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="status-box" style="text-align:center; padding: 1.5rem;">
            <div style="font-size:1.8rem; margin-bottom:0.5rem">⚡</div>
            <div style="font-weight:600; color:#D4D2CC; margin-bottom:0.3rem">Process & Index</div>
            <div style="font-size:0.8rem; color:#555566">Document gets chunked and embedded into FAISS</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="status-box" style="text-align:center; padding: 1.5rem;">
            <div style="font-size:1.8rem; margin-bottom:0.5rem">💬</div>
            <div style="font-weight:600; color:#D4D2CC; margin-bottom:0.3rem">Ask Questions</div>
            <div style="font-size:0.8rem; color:#555566">Get grounded answers from your document instantly</div>
        </div>""", unsafe_allow_html=True)

else:
    # ── Chat history ───────────────────────────────────────────
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    for turn in st.session_state.chat_history:
        # User bubble
        st.markdown(f"""
        <div class="msg-user">
            <div class="bubble">{turn['question']}</div>
        </div>
        """, unsafe_allow_html=True)

        # AI bubble
        st.markdown(f"""
        <div class="msg-ai">
            <div class="ai-avatar">🧠</div>
            <div class="bubble">{turn['answer']}</div>
        </div>
        """, unsafe_allow_html=True)

        # Sources
        if show_sources and turn.get("sources"):
            with st.expander(f"📎  View source chunks  ({len(turn['sources'])} retrieved)"):
                for i, src in enumerate(turn["sources"]):
                    st.markdown(f'<div class="source-label">Chunk {i+1}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="source-block">{src.page_content}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Question input ─────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Ask a question</div>', unsafe_allow_html=True)

    col_input, col_btn = st.columns([5, 1])
    with col_input:
        question = st.text_input(
            "Question",
            placeholder="What is this document about?",
            label_visibility="collapsed",
            key="question_input"
        )
    with col_btn:
        ask = st.button("Ask →", use_container_width=True)

    if ask and question.strip():
        if not api_key:
            st.error("Please enter your Groq API key in the sidebar.")
        else:
            with st.spinner("Searching document and generating answer..."):
                answer, sources = get_answer(
                    question,
                    st.session_state.vectorstore,
                    api_key,
                    num_chunks
                )
            st.session_state.chat_history.append({
                "question": question,
                "answer": answer,
                "sources": sources
            })
            st.rerun()