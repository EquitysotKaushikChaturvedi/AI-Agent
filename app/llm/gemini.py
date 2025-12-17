import google.generativeai as genai
from app.config import settings
from app.llm.base import LLMProvider

class GeminiProvider(LLMProvider):
    def __init__(self):
        self._model = None

    def _get_model(self):
        """Lazy initialization of the model."""
        if not self._model:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            # Switch to reliable & fast 2.5 Flash
            self._model = genai.GenerativeModel('gemini-2.5-flash')
        return self._model

    def generate_response(self, prompt: str) -> str:
        model = self._get_model()
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error communicating with Gemini: {str(e)}"

    def extract_text_from_file(self, file_path: str) -> str:
        """Extracts text from a file using Gemini Vision/Multimodal capabilities."""
        model = self._get_model()
        try:
            print(f"DEBUG: Uploading {file_path} to Gemini for extraction...")
            # genai.upload_file requires >=0.7.0 (we checked)
            uploaded_file = genai.upload_file(file_path)
            
            # Simple prompt to get transcription
            response = model.generate_content([
                uploaded_file, 
                "Extract all text from this document verbatim. formatting is not important, just the content."
            ])
            return response.text
        except Exception as e:
            print(f"DEBUG: Gemini extraction error: {e}")
            return ""
