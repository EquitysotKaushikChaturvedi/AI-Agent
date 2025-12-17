import google.generativeai as genai
from app.config import settings
import time

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

try:
    print("Testing gemini-2.5-flash...")
    start = time.time()
    response = model.generate_content("Hello, reply with 'World' only.")
    print(f"Response: {response.text}")
    print(f"Duration: {time.time() - start:.2f}s")
except Exception as e:
    print(f"Error: {e}")
