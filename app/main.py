from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import ChatRequest, ChatResponse, IngestUrlRequest, IngestResponse
from app.chat_engine import process_message
from app.rag import ingest_file, ingest_url
import shutil
import os
import uuid

app = FastAPI(title="AI Agent Backend", version="1.0.0") # Reload Trigger 3

# Allow Test UI to access API (Localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For local testing we allow all, or could restrict to file:// or localhost
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure temp directory exists for uploads
UPLOAD_DIR = "temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def health_check():
    return {"status": "ok", "service": "AI Agent Backend"}

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    """
    Core Chat API:
    - Load History
    - Retrieve Context
    - LLM Generation
    - Update History
    """
    try:
        response_text = process_message(
            business_id=request.business_id,
            session_id=request.session_id,
            message=request.message
        )
        return ChatResponse(
            response=response_text,
            session_id=request.session_id,
            business_id=request.business_id,
            sources=[] # Optional: Could populate this from RAG return if needed
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/url", response_model=IngestResponse)
def ingest_url_endpoint(request: IngestUrlRequest):
    """Ingest content from a URL into the business vector store."""
    try:
        count = ingest_url(request.url, request.business_id)
        return IngestResponse(
            status="success",
            message=f"Successfully ingested {request.url}",
            chunks_count=count
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/file", response_model=IngestResponse)
def ingest_file_endpoint(
    business_id: str = Form(...),
    file: UploadFile = File(...)
):
    # Ensure dir exists (just in case)
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Save temp file
    file_path = os.path.abspath(os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{file.filename}"))
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        count = ingest_file(file_path, business_id, source_name=file.filename)
        return IngestResponse(
            status="success",
            message=f"Successfully ingested {file.filename}",
            chunks_count=count
        )
    except Exception as e:
         raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up temp file
        if os.path.exists(file_path):
            os.remove(file_path)
