import os
import uuid
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

CHROMA_PERSIST_DIR     = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "rag_knowledge")


# ─── Singleton client ─────────────────────────────────────────────────────────

_client: Optional[chromadb.PersistentClient] = None
_collection = None


def get_chroma_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
    return _client


def get_collection():
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


# ─── CRUD helpers ─────────────────────────────────────────────────────────────

def add_document(content: str, embedding: list[float], metadata: dict) -> str:
    """Store one document with its embedding. Returns doc_id."""
    collection = get_collection()
    doc_id = str(uuid.uuid4())
    # ChromaDB requires all metadata values to be str | int | float | bool
    clean_meta = {k: v for k, v in metadata.items() if v is not None}
    collection.add(
        ids=[doc_id],
        embeddings=[embedding],
        documents=[content],
        metadatas=[clean_meta],
    )
    return doc_id


def query_documents(embedding: list[float], top_k: int = 5) -> dict:
    """Return top_k nearest docs by cosine similarity."""
    collection = get_collection()
    results = collection.query(
        query_embeddings=[embedding],
        n_results=min(top_k, collection.count() or 1),
        include=["documents", "metadatas", "distances"],
    )
    return results


def list_documents(limit: int = 100) -> dict:
    """Return all stored documents (up to limit)."""
    collection = get_collection()
    return collection.get(limit=limit, include=["documents", "metadatas"])


def get_document_count() -> int:
    return get_collection().count()
