import redis
import json
from app.config import settings

# Initialize Redis client
r = redis.from_url(settings.REDIS_URL, decode_responses=True)

MESSAGE_LIMIT = 15

def get_conversation_key(business_id: str, session_id: str) -> str:
    """
    Namespace isolation: Ensure business_id is part of the key.
    Format: memory:{business_id}:{session_id}
    CRITICAL: This structure prevents one business from accessing another's chat history.
    """
    if not business_id or not session_id:
        raise ValueError("business_id and session_id must be non-empty strings")
    return f"memory:{business_id}:{session_id}"

def get_chat_history(business_id: str, session_id: str) -> list:
    """Retrieve last N messages for a specific session within a business context."""
    key = get_conversation_key(business_id, session_id)
    raw_messages = r.lrange(key, 0, -1)
    
    # Debug logging (Meta-data only, no content)
    print(f"DEBUG: [Memory Read] Key={key} Count={len(raw_messages)}")
    
    return [json.loads(m) for m in raw_messages]

def add_message(business_id: str, session_id: str, role: str, content: str):
    """Add a message to the history and trim to strict limit."""
    key = get_conversation_key(business_id, session_id)
    message = json.dumps({"role": role, "content": content})
    
    # Push to end of list
    r.rpush(key, message)
    
    # Trim to keep only the last MESSAGE_LIMIT items
    # Redis LTRIM start stop: -N means Nth from end
    r.ltrim(key, -MESSAGE_LIMIT, -1)
    
    # Set expiry to 24 hours to prevent stale data buildup
    r.expire(key, 86400)
    
    # Debug logging
    print(f"DEBUG: [Memory Write] Key={key} Role={role}")
