from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import run_rag

router = APIRouter()


@router.post("/chat", response_model=ChatResponse, summary="Ask a question")
async def chat(request: ChatRequest):
    """
    Send a question or error query and get a RAG-powered answer.

    - Retrieves relevant docs from ChromaDB
    - Passes context + question to Groq LLM
    - Returns structured answer with sources
    """
    try:
        result = run_rag(query=request.query, top_k=request.top_k)
        return ChatResponse(**result)

    except Exception as e:
        import traceback
        print("\n🔥 FULL ERROR TRACEBACK 🔥")
        traceback.print_exc()   # ✅ shows real error
        raise HTTPException(status_code=500, detail=str(e))
