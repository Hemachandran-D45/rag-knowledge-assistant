import streamlit as st
import requests
import json
from datetime import datetime

# ─── Config ───────────────────────────────────────────────────────────────────

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="RAG Knowledge Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
/* ── Base ── */
[data-testid="stAppViewContainer"] {
    background: #0d0f14;
}
[data-testid="stSidebar"] {
    background: #13151c;
    border-right: 1px solid #1e2130;
}
[data-testid="stSidebar"] * { color: #c9ccd6 !important; }

/* ── Hide default header ── */
header[data-testid="stHeader"] { display: none; }

/* ── Main heading ── */
.app-header {
    display: flex; align-items: center; gap: 12px;
    padding: 24px 0 8px;
}
.app-header h1 {
    font-size: 1.7rem; font-weight: 700; margin: 0;
    background: linear-gradient(90deg, #7c9ef8, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.app-header .badge {
    background: #1e2130; color: #7c9ef8; border: 1px solid #2d3148;
    border-radius: 999px; font-size: 0.72rem; padding: 2px 10px;
    font-weight: 600; letter-spacing: 0.04em;
}

/* ── Chat bubbles ── */
.chat-user {
    background: #1a1f35; border: 1px solid #2d3148;
    border-radius: 16px 16px 4px 16px;
    padding: 14px 18px; margin: 8px 0; color: #dde1f0;
    font-size: 0.94rem; line-height: 1.6;
}
.chat-assistant {
    background: #12151f; border: 1px solid #1e2130;
    border-radius: 16px 16px 16px 4px;
    padding: 14px 18px; margin: 8px 0; color: #c9ccd6;
    font-size: 0.94rem; line-height: 1.6;
}
.chat-meta {
    display: flex; gap: 10px; align-items: center;
    margin-top: 8px; flex-wrap: wrap;
}
.chip {
    font-size: 0.72rem; padding: 2px 10px; border-radius: 999px;
    font-weight: 500; border: 1px solid;
}
.chip-source  { background: #1a2a1a; color: #6abf6a; border-color: #2a4a2a; }
.chip-error   { background: #2a1a1a; color: #e06c75; border-color: #4a2a2a; }
.chip-high    { background: #1a2a1a; color: #6abf6a; border-color: #2a4a2a; }
.chip-medium  { background: #2a2a1a; color: #e5c07b; border-color: #4a4a1a; }
.chip-low     { background: #2a1a1a; color: #e06c75; border-color: #4a2a2a; }
.chip-info    { background: #1a1f35; color: #7c9ef8; border-color: #2d3148; }

/* ── Status bar ── */
.status-bar {
    display: flex; gap: 16px; padding: 10px 0;
    border-bottom: 1px solid #1e2130; margin-bottom: 16px;
}
.status-item { font-size: 0.78rem; color: #6b7080; }
.status-item .dot { display: inline-block; width: 6px; height: 6px;
    border-radius: 50%; margin-right: 5px; }
.dot-green { background: #6abf6a; }
.dot-red   { background: #e06c75; }
.dot-gray  { background: #6b7080; }

/* ── Input ── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #13151c !important;
    border: 1px solid #2d3148 !important;
    color: #dde1f0 !important;
    border-radius: 10px !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: #7c9ef8 !important;
    box-shadow: 0 0 0 2px rgba(124,158,248,0.15) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #3d52b5, #6247aa) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    letter-spacing: 0.02em !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #13151c; border: 1px solid #1e2130; border-radius: 10px;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
    background: #13151c !important; border: 1px solid #2d3148 !important;
    color: #dde1f0 !important;
}

/* ── Scrollable chat area ── */
.chat-scroll {
    max-height: 60vh;
    overflow-y: auto;
    padding-right: 4px;
}
</style>
""", unsafe_allow_html=True)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def api_post(endpoint: str, payload: dict) -> dict | None:
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=60)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Make sure FastAPI is running on port 8000.")
        return None
    except Exception as e:
        st.error(f"API error: {e}")
        return None


def api_get(endpoint: str) -> dict | None:
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        return None
    except Exception as e:
        return None


def get_health():
    return api_get("/health")


def confidence_chip(conf: str) -> str:
    return f'<span class="chip chip-{conf}">● {conf.upper()} confidence</span>'


def source_chip(src: str) -> str:
    return f'<span class="chip chip-source">📚 {src}</span>'


def error_chip(code: str) -> str:
    return f'<span class="chip chip-error">⚠ Error {code}</span>'


# ─── Session state ────────────────────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []

if "doc_count" not in st.session_state:
    st.session_state.doc_count = 0


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🧠 RAG Assistant")
    st.markdown("---")

    # Health
    health = get_health()
    if health:
        db_dot  = "dot-green" if health["vector_db"] == "connected" else "dot-red"
        llm_dot = "dot-green" if health["llm"] == "configured"      else "dot-red"
        st.markdown(f"""
        <div style="margin-bottom:12px">
            <div class="status-item"><span class="dot {db_dot}"></span>ChromaDB: {health['vector_db']}</div>
            <div class="status-item"><span class="dot {llm_dot}"></span>Groq LLM: {health['llm']}</div>
            <div class="status-item"><span class="dot dot-green"></span>Documents: {health['total_documents']}</div>
        </div>
        """, unsafe_allow_html=True)
        st.session_state.doc_count = health["total_documents"]
    else:
        st.warning("Backend offline")

    st.markdown("---")

    # Navigation
    page = st.radio(
        "Navigate",
        ["💬 Chat", "➕ Add Knowledge", "📂 Browse Knowledge"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    # Quick-add error shortcut
    st.markdown("**Quick Error Lookup**")
    quick_err = st.text_input("Error code", placeholder="e.g. 129", key="quick_err")
    if st.button("🔍 Look up") and quick_err:
        st.session_state.quick_query = f"Error {quick_err} — what causes it and how do I fix it?"
        st.session_state.messages.append({
            "role": "user",
            "content": st.session_state.quick_query,
        })
        with st.spinner("Retrieving…"):
            result = api_post("/chat", {"query": st.session_state.quick_query, "top_k": 5})
        if result:
            st.session_state.messages.append({"role": "assistant", "result": result})
        st.rerun()

    st.markdown("---")
    if st.button("🗑 Clear chat"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.72rem;color:#444;'>FastAPI · LangChain · ChromaDB · Groq</div>",
        unsafe_allow_html=True,
    )


# ─── Page: Chat ───────────────────────────────────────────────────────────────

if "💬 Chat" in page:
    st.markdown("""
    <div class="app-header">
        <h1>Knowledge Assistant</h1>
        <span class="badge">RAG · Groq</span>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.doc_count == 0:
        st.info("📭 No documents in the knowledge base yet. Go to **Add Knowledge** to add some.")

    # Chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(
                    f'<div class="chat-user">🧑 {msg["content"]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                result = msg["result"]
                answer = result.get("answer", "")
                sources    = result.get("source_documents", [])
                err_code   = result.get("error_code_detected")
                confidence = result.get("confidence", "medium")

                chips = ""
                if err_code:
                    chips += error_chip(err_code)
                chips += confidence_chip(confidence)
                for s in sources:
                    chips += source_chip(s)

                st.markdown(
                    f'<div class="chat-assistant">🤖 {answer}'
                    f'<div class="chat-meta">{chips}</div></div>',
                    unsafe_allow_html=True,
                )

    # Input
    st.markdown("<br>", unsafe_allow_html=True)
    col_input, col_btn = st.columns([5, 1])

    with col_input:
        user_input = st.text_input(
            "Ask a question",
            placeholder="e.g. 'Error 129 in workbasket' or 'What is the SOP for claim submission?'",
            label_visibility="collapsed",
            key="chat_input",
        )
    with col_btn:
        send = st.button("Send →", use_container_width=True)

    if send and user_input.strip():
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.spinner("Thinking…"):
            result = api_post("/chat", {"query": user_input, "top_k": 5})

        if result:
            st.session_state.messages.append({"role": "assistant", "result": result})
        st.rerun()


# ─── Page: Add Knowledge ──────────────────────────────────────────────────────

elif "➕ Add Knowledge" in page:
    st.markdown("""
    <div class="app-header">
        <h1>Add Knowledge</h1>
        <span class="badge">Vector Store</span>
    </div>
    """, unsafe_allow_html=True)

    with st.form("add_form", clear_on_submit=True):
        st.markdown("**Knowledge content** *(required)*")
        content = st.text_area(
            "Content",
            placeholder="Paste your SOP, error description, fix steps, or any knowledge...",
            height=180,
            label_visibility="collapsed",
        )

        st.markdown("**Metadata** *(optional — improves retrieval)*")
        col1, col2, col3 = st.columns(3)
        with col1:
            error_code = st.text_input("Error code", placeholder="e.g. 129")
        with col2:
            module = st.text_input("Module", placeholder="e.g. ClaimWorkBasket")
        with col3:
            category = st.selectbox("Category", ["", "SOP", "error", "fix", "guide", "other"])

        submitted = st.form_submit_button("➕ Add to Knowledge Base", use_container_width=True)

    if submitted:
        if not content.strip():
            st.warning("Content cannot be empty.")
        else:
            payload = {
                "content": content,
                "error_code": error_code or None,
                "module": module or None,
                "category": category or None,
            }
            with st.spinner("Embedding and storing…"):
                result = api_post("/add", payload)

            if result and result.get("success"):
                st.success(f"✅ Added! Document ID: `{result['doc_id']}`")
                st.session_state.doc_count += 1
            elif result:
                st.error(f"Failed: {result.get('message')}")

    # ── Bulk upload ──
    st.markdown("---")
    st.markdown("#### 📁 Bulk Upload (JSON)")

    st.markdown("""
    Upload a `.json` file with an array of objects:
    ```json
    [
      {"content": "Error 129 ...", "error_code": "129", "module": "WorkBasket", "category": "error"},
      {"content": "SOP for claim ...", "module": "Claims", "category": "SOP"}
    ]
    ```
    """)

    uploaded = st.file_uploader("Upload JSON", type=["json"])
    if uploaded:
        try:
            items = json.load(uploaded)
            if st.button(f"📤 Upload {len(items)} documents"):
                progress = st.progress(0)
                success_count = 0
                for i, item in enumerate(items):
                    r = api_post("/add", item)
                    if r and r.get("success"):
                        success_count += 1
                    progress.progress((i + 1) / len(items))
                st.success(f"✅ Uploaded {success_count}/{len(items)} documents.")
        except Exception as e:
            st.error(f"Invalid JSON: {e}")


# ─── Page: Browse Knowledge ───────────────────────────────────────────────────

elif "📂 Browse Knowledge" in page:
    st.markdown("""
    <div class="app-header">
        <h1>Knowledge Base</h1>
        <span class="badge">Browse</span>
    </div>
    """, unsafe_allow_html=True)

    data = api_get("/documents")

    if data is None:
        st.error("Could not load documents. Is the backend running?")
    elif data["total"] == 0:
        st.info("No documents stored yet.")
    else:
        st.markdown(f"**{data['total']} documents** in the knowledge base")

        # Filter bar
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            search_text = st.text_input("Search content", placeholder="Filter by keyword…")
        with col_f2:
            cats = list({d["metadata"].get("category", "") for d in data["documents"]})
            cats = ["All"] + sorted(c for c in cats if c)
            filter_cat = st.selectbox("Category", cats)

        filtered = data["documents"]
        if search_text:
            filtered = [d for d in filtered if search_text.lower() in d["content_preview"].lower()]
        if filter_cat != "All":
            filtered = [d for d in filtered if d["metadata"].get("category") == filter_cat]

        st.markdown(f"*Showing {len(filtered)} results*")
        st.markdown("---")

        for doc in filtered:
            meta = doc["metadata"]
            tags = ""
            if meta.get("error_code"):
                tags += f'<span class="chip chip-error">⚠ Error {meta["error_code"]}</span> '
            if meta.get("module"):
                tags += f'<span class="chip chip-info">📦 {meta["module"]}</span> '
            if meta.get("category"):
                tags += f'<span class="chip chip-source">🏷 {meta["category"]}</span>'

            with st.expander(f"📄 {doc['content_preview'][:70]}…"):
                st.markdown(f'<div style="margin-bottom:8px">{tags}</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div style="color:#c9ccd6;font-size:0.9rem;line-height:1.7">{doc["content_preview"]}</div>',
                    unsafe_allow_html=True,
                )
                st.caption(f"ID: `{doc['doc_id']}`")
