from app.config import settings
from app.llm.base import LLMProvider
from app.llm.gemini import GeminiProvider
from app.llm.openai import OpenAIProvider
from app.memory import get_chat_history, add_message
from app.rag import rag_service
from app.prompts import build_prompt

def get_llm_provider() -> LLMProvider:
    """Factory to get the configured LLM provider."""
    provider = settings.LLM_PROVIDER.lower()
    if provider == "openai":
        return OpenAIProvider()
    elif provider == "gemini":
        return GeminiProvider()
    else:
        # Default fallback
        return GeminiProvider()

def process_message(business_id: str, session_id: str, message: str) -> str:
    """
    Main orchestration loop:
    1. Load History (Redis)
    2. Retrieve Knowledge (FAISS)
    3. Build Prompt (System + Context + History + User)
    4. Generate Answer (LLM)
    5. Save Trace (Redis)
    """
    # 1. Load context
    history = get_chat_history(business_id, session_id)
    
    # 2. RAG Retrieval
    knowledge = rag_service.search(message, business_id)
    
    # 3. Construct Prompt
    # Note: We pass the 'current' message separately to the prompt builder
    prompt = build_prompt(business_id, knowledge, history, message)
    
    # 4. LLM Generation
    llm = get_llm_provider()
    response_text = llm.generate_response(prompt)
    
    # 5. Save loop to memory
    # Save the interaction to Redis for next time
    add_message(business_id, session_id, "user", message)
    add_message(business_id, session_id, "assistant", response_text)
    
    return response_text
