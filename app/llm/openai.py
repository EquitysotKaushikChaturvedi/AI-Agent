from app.config import settings
from app.llm.base import LLMProvider
# import openai # Intentionally not imported globally to avoid errors if not installed

class OpenAIProvider(LLMProvider):
    def __init__(self):
        self._client = None

    def _get_client(self):
        if not self._client:
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is not set.")
            # Local import to allow file processing without openai installed if not used
            from openai import OpenAI
            self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    def generate_response(self, prompt: str) -> str:
        client = self._get_client()
        try:
            response = client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error communicating with OpenAI: {str(e)}"
