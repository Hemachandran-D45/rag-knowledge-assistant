import os
import re
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage
from dotenv import load_dotenv

from app.services.embedding import embed_text
from app.db.chroma_client import query_documents

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL   = os.getenv("GROQ_MODEL", "llama3-8b-8192")
TOP_K        = int(os.getenv("TOP_K_RESULTS", "5"))

# ─── LLM singleton ───────────────────────────────────────────────────────────

_llm = None


def get_llm() -> ChatGroq:
    global _llm
    if _llm is None:
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing")

        _llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name=GROQ_MODEL,
            temperature=0.2,
            max_tokens=256,
        )
    return _llm


# ─── Error-code extractor ─────────────────────────────────────────────────────

def extract_error_code(query: str) -> str | None:
    match = re.search(r"\b(\d{2,6})\b", query)
    return match.group(1) if match else None


# ─── Core RAG pipeline ────────────────────────────────────────────────────────

def run_rag(query: str, top_k: int = TOP_K) -> dict:

    # 1. Detect error code
    error_code = extract_error_code(query)

    # 2. Retrieve relevant docs
    query_embedding = embed_text(query)
    results = query_documents(query_embedding, top_k=top_k)

    documents = results.get("documents") or [[]]
    metas     = results.get("metadatas") or [[]]
    dists     = results.get("distances") or [[]]

    docs      = documents[0] if documents else []
    metadatas = metas[0] if metas else []
    distances = dists[0] if dists else []

    # 3. Build context string
    if docs:
        context_parts = []
        for i, (doc, meta, dist) in enumerate(zip(docs, metadatas, distances), 1):
            meta = meta or {}

            meta_info = ""
            if meta.get("error_code"):
                meta_info += f" [Error: {meta['error_code']}]"
            if meta.get("module"):
                meta_info += f" [Module: {meta['module']}]"
            if meta.get("category"):
                meta_info += f" [Type: {meta['category']}]"

            context_parts.append(f"[Doc {i}{meta_info}]\n{doc}")

        context = "\n\n".join(context_parts)
    else:
        context = "No relevant documents found in the knowledge base."

    # 4. Determine confidence
    confidence = "low"
    if distances and distances[0] < 0.3:
        confidence = "high"
    elif distances and distances[0] < 0.6:
        confidence = "medium"

    # 5. Build prompt
    system_prompt = """You are an intelligent support assistant for enterprise software.

Rules:
- Use ONLY the given context
- If not enough info, say you don't know
- Be concise and structured
- Use bullet points for steps
- Never hallucinate"""

    user_prompt = f"""Context:
{context}

Question: {query}
{"Error code: " + error_code if error_code else ""}

Answer:"""

    # 6. Call LLM
    llm = get_llm()

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ])

    answer = response.content

    # 7. Sources
    sources = []
    for meta in metadatas:
        meta = meta or {}
        label = meta.get("module") or meta.get("category") or "Knowledge base"
        if label not in sources:
            sources.append(label)

    return {
        "answer": answer,
        "source_documents": sources,
        "error_code_detected": error_code,
        "confidence": confidence,
    }