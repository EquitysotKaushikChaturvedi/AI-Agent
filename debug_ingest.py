from app.rag import ingest_file
import sys
import os

# Mock settings if needed (but we have .env)
# We need to make sure we can import from app
sys.path.append(os.getcwd())

def test():
    print("Testing Ingestion...")
    try:
        count = ingest_file("test_ingest.txt", "test_business", "test_source")
        print(f"Ingest result: {count} chunks")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test()
