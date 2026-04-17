from pydantic import BaseModel, Field
from typing import Optional


# ─── Chat ─────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User question or error query")
    top_k: Optional[int] = Field(5, ge=1, le=20, description="Number of docs to retrieve")

class ChatResponse(BaseModel):
    answer: str
    source_documents: list[str] = []
    error_code_detected: Optional[str] = None
    confidence: str = "medium"  # low | medium | high


# ─── Add Knowledge ────────────────────────────────────────────────────────────

class AddRequest(BaseModel):
    content: str = Field(..., min_length=10, description="Knowledge text to store")
    # Optional structured metadata for smarter retrieval
    error_code: Optional[str] = Field(None, description="e.g. '129'")
    module: Optional[str] = Field(None, description="e.g. 'ClaimWorkBasket'")
    category: Optional[str] = Field(None, description="e.g. 'SOP' | 'error' | 'fix'")

class AddResponse(BaseModel):
    success: bool
    message: str
    doc_id: str


# ─── Documents ────────────────────────────────────────────────────────────────

class DocumentItem(BaseModel):
    doc_id: str
    content_preview: str
    metadata: dict

class DocumentsResponse(BaseModel):
    total: int
    documents: list[DocumentItem]


# ─── Health ───────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    vector_db: str
    llm: str
    total_documents: int
