from fastapi import APIRouter, HTTPException
from app.models.schemas import AddRequest, AddResponse, DocumentsResponse, DocumentItem
from app.services.embedding import embed_text
from app.db.chroma_client import add_document, list_documents

router = APIRouter()


@router.post("/add", response_model=AddResponse, summary="Add knowledge")
async def add_knowledge(request: AddRequest):
    """
    Add a new piece of knowledge to the vector database.

    Optionally tag with:
    - `error_code` — for error-based retrieval (e.g. '129')
    - `module` — the software module (e.g. 'ClaimWorkBasket')
    - `category` — type of content: 'SOP' | 'error' | 'fix' | 'guide'
    """
    try:
        embedding = embed_text(request.content)
        metadata = {
            "error_code": request.error_code,
            "module":     request.module,
            "category":   request.category,
        }
        doc_id = add_document(
            content=request.content,
            embedding=embedding,
            metadata=metadata,
        )
        return AddResponse(
            success=True,
            message="Knowledge added successfully.",
            doc_id=doc_id,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add document: {str(e)}")


@router.get("/documents", response_model=DocumentsResponse, summary="List stored documents")
async def list_documents_route():
    """Return all stored knowledge documents (preview + metadata)."""
    try:
        result = list_documents(limit=200)
        items = []
        ids   = result.get("ids", [])
        docs  = result.get("documents", [])
        metas = result.get("metadatas", [])

        for doc_id, content, meta in zip(ids, docs, metas):
            items.append(DocumentItem(
                doc_id=doc_id,
                content_preview=content[:200] + ("…" if len(content) > 200 else ""),
                metadata=meta or {},
            ))
        return DocumentsResponse(total=len(items), documents=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")
