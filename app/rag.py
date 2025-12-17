import os
import faiss
import pickle
import numpy as np
import requests
from bs4 import BeautifulSoup
import pdfplumber
import docx
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import uuid

# Global lazy model
_EMBEDDING_MODEL = None

def get_embedding_model():
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is None:
        # Load local model (fast and free)
        _EMBEDDING_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
    return _EMBEDDING_MODEL

class VectorStore:
    def __init__(self, index_path="vector_store/faiss.index", metadata_path="vector_store/metadata.pkl"):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.dimension = 384 # all-MiniLM-L6-v2 output dimension
        self.index = None
        self.metadata = {} # Map ID (int) -> Dict
        self._load_store()

    def _load_store(self):
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, "rb") as f:
                    self.metadata = pickle.load(f)
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
            self.metadata = {}

    def clear(self):
        """Resets the in-memory index and metadata, and removes files."""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = {}
        if os.path.exists(self.index_path):
            os.remove(self.index_path)
        if os.path.exists(self.metadata_path):
            os.remove(self.metadata_path)

    def _save_store(self):
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)

    def add_text(self, text: str, meta: Dict):
        """
        Add text chunk to index. meta MUST include 'business_id'.
        """
        print(f"DEBUG: Adding text to index for business {meta.get('business_id')}: {text[:50]}...")
        model = get_embedding_model()
        vector = model.encode([text])
        faiss.normalize_L2(vector) # Good practice for cosine similarity approximation with L2
        
        self.index.add(vector)
        # FAISS adds sequentially. The ID of the new vector is ntotal - 1
        vector_id = self.index.ntotal - 1
        
        # Store metadata
        self.metadata[vector_id] = {
            "text": text,
            **meta
        }
        self._save_store()

    def search(self, query: str, business_id: str, k: int = 5) -> List[Dict]:
        """
        Search for relevant chunks.
        Strictly filters by business_id.
        """
        if self.index.ntotal == 0:
            return []

        model = get_embedding_model()
        query_vector = model.encode([query])
        faiss.normalize_L2(query_vector)

        # Retrieve more candidates than k because we need to filter
        search_k = min(k * 5, self.index.ntotal) 
        distances, indices = self.index.search(query_vector, search_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1: continue
            
            meta = self.metadata.get(idx, {})
            # CRITICAL ISOLATION LOGIC:
            # We strictly filter results by 'business_id'.
            # Even if vectors are close in embedding space, if the business_id doesn't match,
            # the data is treated as invisible. This prevents cross-tenant leakage.
            if meta.get('business_id') == business_id:
                results.append(meta['text'])
                if len(results) >= k:
                    break
        
        return results

# --- Ingestion Helpers ---

def ingest_file(file_path: str, business_id: str, source_name: str) -> int:
    """Ingests a file, chunks it, and adds to valid vector store. Returns chunk count."""
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if ext == ".pdf":
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    print(f"DEBUG: Page {i} len: {len(page_text)}")
                    text += page_text + "\n"
                else:
                    print(f"DEBUG: Page {i} extraction failed (None/Empty)")
    print(f"DEBUG: Total extracted text length: {len(text)}")
    elif ext == ".docx":
        doc = docx.Document(file_path)
        text = "\n".join([p.text for p in doc.paragraphs])
    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    chunks = _chunk_text(text)
    
    # Logic for Image-based PDF fallback
    if len(chunks) == 0 and ext == ".pdf":
        print("DEBUG: Zero chunks from local parse. Attempting Gemini OCR fallback.")
        try:
            # Import here to avoid circular dependencies if any
            from app.llm.gemini import GeminiProvider
            llm = GeminiProvider()
            ocr_text = llm.extract_text_from_file(file_path)
            if ocr_text:
                print(f"DEBUG: Gemini extraction success. Length: {len(ocr_text)}")
                text = ocr_text
                # Re-chunk
                chunks = _chunk_text(text)
        except Exception as e:
             print(f"DEBUG: Gemini fallback failed: {e}")

    # Use global service to maintain consistent state if in-memory, 
    # though persistence handles disk. But for test seeing updates immediately:
    from app.rag import rag_service 
    
    for chunk in chunks:
        rag_service.add_text(chunk, {
            "business_id": business_id,
            "source_type": "file",
            "source_name": source_name
        })
    
    return len(chunks)

def ingest_url(url: str, business_id: str) -> int:
    """Ingests content from a URL."""
    resp = requests.get(url)
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    # Extract visible text
    for script in soup(["script", "style"]):
        script.extract()
    text = soup.get_text()
    
    # Simple cleaning
    lines = (line.strip() for line in text.splitlines())
    chunks = [phrase.strip() for line in lines for phrase in line.split("  ") if phrase.strip()]
    text = '\n'.join(chunk for chunk in chunks if chunk)

    chunks = _chunk_text(text)
    from app.rag import rag_service

    for chunk in chunks:
        rag_service.add_text(chunk, {
            "business_id": business_id,
            "source_type": "url",
            "source_name": url
        })
    
    return len(chunks)

def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Simple sliding window chunking."""
    tokens = text.split() # Naive whitespace tokenization
    print(f"DEBUG: Total tokens: {len(tokens)}")
    chunks = []
    for i in range(0, len(tokens), chunk_size - overlap):
        chunk = " ".join(tokens[i:i + chunk_size])
        if len(chunk) > 50: # Ignore tiny chunks
            chunks.append(chunk)
    return chunks

# Global store instance for ease of use
rag_service = VectorStore()
