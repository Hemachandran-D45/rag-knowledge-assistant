
## venv\Scripts\activate
## pip install -r requirements.txt

## python -m uvicorn app.main:app --reload --port 8000

## python seed_data.py
## python -m streamlit run frontend/streamlit_app.py

---

## 📁 Project Structure

```
rag_assistant/
│
├── app/
│   ├── main.py              ← FastAPI entry point
│   ├── routes/
│   │   ├── chat.py          ← POST /chat
│   │   └── add.py           ← POST /add, GET /documents
│   ├── services/
│   │   ├── rag_service.py   ← Retrieval + Groq LLM pipeline
│   │   └── embedding.py     ← sentence-transformers wrapper
│   ├── db/
│   │   └── chroma_client.py ← ChromaDB CRUD
│   └── models/
│       └── schemas.py       ← Pydantic request/response models
│
├── frontend/
│   └── streamlit_app.py     ← Full chat + knowledge management UI
│
├── seed_data.py             ← Sample SOP + error data loader
├── .env.example             ← Config template
├── requirements.txt
└── README.md
```

Add knowledge to the vector database.

```json
{
  "content": "Error 129 occurs when...",
  "error_code": "129",
  "module": "ClaimWorkBasket",
  "category": "error"
}
```