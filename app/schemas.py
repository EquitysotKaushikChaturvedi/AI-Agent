from pydantic import BaseModel
from typing import Optional, List

# --- CHAT SCHEMAS ---
class ChatRequest(BaseModel):
    message: str
    session_id: str
    business_id: str

class ChatResponse(BaseModel):
    response: str
    session_id: str
    business_id: str
    sources: Optional[List[str]] = []

# --- INGESTION SCHEMAS ---
class IngestUrlRequest(BaseModel):
    url: str
    business_id: str

class IngestResponse(BaseModel):
    status: str
    message: str
    chunks_count: int
