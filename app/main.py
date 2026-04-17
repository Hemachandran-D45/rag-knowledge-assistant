from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.routes.chat import router as chat_router
from app.routes.add  import router as add_router
from app.db.chroma_client import get_document_count
from app.models.schemas import HealthResponse

load_dotenv()

# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="RAG Knowledge Assistant",
    description="FastAPI + LangChain + ChromaDB + Groq — intelligent knowledge retrieval",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow Streamlit frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routes ───────────────────────────────────────────────────────────────────

app.include_router(chat_router, tags=["Chat"])
app.include_router(add_router,  tags=["Knowledge"])


# ─── Health check ─────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health():
    """Check system status: DB connection, LLM config, document count."""
    try:
        doc_count = get_document_count()
        db_status = "connected"
    except Exception:
        doc_count = 0
        db_status = "error"

    import os
    groq_key = os.getenv("GROQ_API_KEY", "")
    llm_status = "configured" if groq_key and groq_key != "your_groq_api_key_here" else "missing key"

    return HealthResponse(
        status="ok" if db_status == "connected" and llm_status == "configured" else "degraded",
        vector_db=db_status,
        llm=llm_status,
        total_documents=doc_count,
    )


@app.get("/", tags=["System"])
async def root():
    return {"message": "RAG Assistant API is running. Visit /docs for the API explorer."}
