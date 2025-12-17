from app.llm.gemini import GeminiProvider
import time
import os

# Path to the user's uploaded image (from metadata)
IMG_PATH = "C:/Users/Delll/.gemini/antigravity/brain/8901c419-e605-4f61-8be9-51ee61fcb2fe/uploaded_image_1765973248538.png"

def test():
    print(f"Testing OCR on: {IMG_PATH}")
    if not os.path.exists(IMG_PATH):
        print("Image file not found!")
        return

    llm = GeminiProvider()
    
    start = time.time()
    print("Starting extraction...")
    try:
        text = llm.extract_text_from_file(IMG_PATH)
        duration = time.time() - start
        
        print(f"\n--- SUCCESS ---")
        print(f"Duration: {duration:.2f} seconds")
        print(f"Extracted Length: {len(text)}")
        print(f"Preview: {text[:200]}...")
    except Exception as e:
        print(f"\n--- FAILED ---")
        print(f"Error: {e}")

if __name__ == "__main__":
    test()
