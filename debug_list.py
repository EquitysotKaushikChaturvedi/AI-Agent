import google.generativeai as genai
from app.config import settings

def run():
    genai.configure(api_key=settings.GEMINI_API_KEY)
    print("--- MODELS ---")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
    except Exception as e:
        print(f"Error: {e}")
    print("--- END ---")

if __name__ == "__main__":
    run()
