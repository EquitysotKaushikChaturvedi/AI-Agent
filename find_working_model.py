import google.generativeai as genai
from app.config import settings
import json
import os

CANDIDATES = [
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-1.5-flash-001",
    "gemini-1.5-pro-001",
    "gemini-1.0-pro",
    "gemini-pro",
    "gemini-1.0-pro-latest",
    "gemini-1.0-pro-001"
]

def check():
    results = {"working_model": None, "log": []}
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Check listed models
        try:
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    name = m.name.replace('models/', '')
                    results["log"].append(f"Found API model: {name}")
                    # Prioritize testing API models
                    if name not in CANDIDATES:
                        CANDIDATES.insert(0, name) 
        except Exception as e:
            results["log"].append(f"List failed: {str(e)}")

        # Test generation
        for model_name in CANDIDATES:
            try:
                model = genai.GenerativeModel(model_name)
                resp = model.generate_content("Hello")
                if resp.text:
                    results["working_model"] = model_name
                    results["log"].append(f"SUCCESS: {model_name}")
                    break
            except Exception as e:
                results["log"].append(f"FAILED: {model_name} ({str(e)})")
                
    except Exception as e:
        results["error"] = str(e)
        
    with open("result.json", "w") as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    check()
