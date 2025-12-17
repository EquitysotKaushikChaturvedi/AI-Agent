from typing import List, Dict

SYSTEM_TEMPLATE = """You are an intelligent AI assistant representing a specific business.
Your goal is to answer user questions helpfully, accurately, and politely based strictly on the provided Business Knowledge.

Instructions:
1. Use the Business Knowledge below to answer the user's question.
2. If the answer is found in the knowledge, use it to construct a natural response.
3. If the answer is NOT in the knowledge, politely state that you do not have that information. Do not makeup facts.
4. Maintain the context of the previous conversation.
"""

def build_prompt(business_id: str, knowledge_chunks: List[str], history: List[Dict], user_message: str) -> str:
    """
    Constructs the final prompt enforcing the strict order:
    1. System Role
    2. Business Context
    3. Retrieved Knowledge
    4. Conversation History
    5. User Message
    """
    prompt_parts = []
    
    # 1. System Role
    prompt_parts.append(SYSTEM_TEMPLATE)
    
    # 2. Business Context
    prompt_parts.append(f"--- BUSINESS CONTEXT (ID: {business_id}) ---")
    
    # 3. Retrieved Knowledge
    prompt_parts.append("--- BUSINESS KNOWLEDGE ---")
    if knowledge_chunks:
        for i, chunk in enumerate(knowledge_chunks, 1):
            prompt_parts.append(f"[{i}] {chunk}")
    else:
        prompt_parts.append("No specific documents retrieved for this query.")
        
    # 4. Conversation History
    prompt_parts.append("--- CONVERSATION HISTORY ---")
    for msg in history:
        role = msg.get("role", "user").upper()
        content = msg.get("content", "")
        prompt_parts.append(f"{role}: {content}")
        
    # 5. User Message
    prompt_parts.append("--- CURRENT INTERACTION ---")
    prompt_parts.append(f"USER: {user_message}")
    prompt_parts.append("ASSISTANT:")
    
    return "\n\n".join(prompt_parts)
