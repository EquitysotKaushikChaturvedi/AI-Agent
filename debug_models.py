import google.generativeai as genai
from app.config import settings
import sys

def list_models():
    print(f"Using API Key: {settings.GEMINI_API_KEY[:10]}...")
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        print("Connected. Listing models...")
        
        models = list(genai.list_models())
        found = False
        for m in models:
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name} (Display: {m.display_name})")
                if "gemini" in m.name:
                    found = True
        
        if not found:
            print("\nWARNING: No 'gemini' models found. Your key might be restricted or legacy (PaLM only).")
            
    except Exception as e:
        print(f"\nERROR: Could not list models.\n{e}")

if __name__ == "__main__":
    list_models()
