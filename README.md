# Botpress-Style AI Backend Agent

## 🎯 Executive Summary
This project represents the **pure AI layer** of a modern conversational platform, constructed with the same architectural principles as **Botpress** or **Voiceflow**.

It serves as the isolated "Brain" of the operation.
- **Role**: Accept a user message + context -> Return a smart, grounded response.
- **Philosophy**: Stateless API with stateful backing services (Redis/FAISS).
- **Security**: Strictly enforces multi-tenancy. Business A never sees Business B's data.

## 🏗️ Architecture Explained

### Why Redis? (Short-Term Memory)
We use Redis instead of a SQL database for chat history because:
1. **Speed**: Chat context needs to be read/written in milliseconds.
2. **Volatility**: Chat history is ephemeral. It expires automatically (TTL).
3. **Structure**: Redis Lists (`RPUSH`/`LRANGE`) are perfect for chronological message logs.

**Inspection**:
```bash
redis-cli
KEYS "memory:*"
LRANGE "memory:biz_001:sess_001" 0 -1
```

### Why FAISS? (Long-Term Knowledge)
FAISS (Facebook AI Similarity Search) is used for the "RAG" (Retrieval Augmented Generation) pipeline.
- It converts text into mathematical vectors (numbers).
- It allows us to find the "nearest" document chunk to a user's question.
- **There is no table view**: It's a high-dimensional vector space, not a spreadsheet.

**Inspection**:
Use the included utility script to peek inside the vector store:
```bash
python inspect_rag.py "biz_001"
```

## 📂 Project Structure

- `app/`
  - `llm/`: **Provider Abstraction**. Switch between Gemini/OpenAI effortlessly.
  - `memory.py`: **Redis Wrapper**. Handles strict namespacing `memory:{business_id}:{session_id}`.
  - `rag.py`: **Vector Engine**. Manages embedding, chunking, and strict business_id filtering.
  - `main.py`: **FastAPI**. The entry point for the REST interface.
- `test_ui/`: **Debug Interface**. A standalone HTML/JS dashboard for testing the AI.

## ⚡ Quick Start

### 1. Prerequisites
- Python 3.10+
- Redis (`redis-server`)
- Google Gemini API Key

### 2. Setup
```bash
cd ai-agent
python -m venv venv
# Activate venv (Windows: venv\Scripts\activate, Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

### 3. Config
Copy `.env.example` to `.env` and set your `GEMINI_API_KEY`.

### 4. Run Server
```bash
uvicorn app.main:app --reload
```
Server runs at `http://localhost:8000`.

## 🧪 How to Test

### Method A: The Test Console (Recommended)
We have included a temporary UI for easy debugging.
1. Ensure the server is running.
2. Open `test_ui/index.html` in your browser (just double-click it).
3. Enter a `Business ID` (e.g., `test_biz`) and `Session ID`.
4. Upload a document (PDF/TXT) via the "Ingest" panel.
5. Chat with the agent in the right-hand panel.

### Method B: Swagger UI
1. Go to `http://localhost:8000/docs`.
2. Use `POST /ingest/file` to upload data.
3. Use `POST /chat` to send messages.

### Method C: Automated Script
Run the verification suite to prove isolation security:
```bash
python test_local.py
```

## 🛡️ Security & Scalability
- **Isolation**: Every Redis key and FAISS vector is tagged with `business_id`.
- **Lazy Loading**: Heavy AI models load only when needed, keeping startup fast.
- **Docker**: Intentionally omitted for this development phase. The codebase is clean and ready for containerization when needed.


