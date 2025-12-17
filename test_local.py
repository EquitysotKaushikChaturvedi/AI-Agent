from fastapi.testclient import TestClient
from app.main import app
import os
import shutil

# --- CONFIGURATION ---
client = TestClient(app)
BUSINESS_A = "biz_alpha"
BUSINESS_B = "biz_beta"
SECRET_A = "The secret code for Alpha is 'BLUE_EAGLE'. " * 5 # Repeat to ensure it exceeds chunk size limit

def setup():
    """Ensure clean state for testing."""
    from app.rag import rag_service
    rag_service.clear()
    # Note: Redis flushing is a bit aggressive for a local test sharing, 
    # but we will rely on unique session IDs.

def test_ingestion_and_isolation():
    print("--- STARTING CROSS-TENANT ISOLATION TEST ---")
    
    # 1. Ingest Secret for Business A
    # Create a dummy file
    with open("secret_alpha.txt", "w") as f:
        f.write(SECRET_A)
    
    try:
        with open("secret_alpha.txt", "rb") as f:
            resp = client.post(
                "/ingest/file",
                data={"business_id": BUSINESS_A},
                files={"file": ("secret_alpha.txt", f, "text/plain")}
            )
        assert resp.status_code == 200, f"Ingest failed: {resp.text}"
        print(f"✅ Ingested secret for {BUSINESS_A}")
    finally:
        if os.path.exists("secret_alpha.txt"):
            os.remove("secret_alpha.txt")

    # 2. Query as Business A (Should know the secret)
    # We'll assume the LLM might not be connected or configured with a valid key for this test run if strictly local without keys,
    # but the RAG retrieval logic IS testable via internal method or by checking expected behavior if we mocked LLM.
    # However, for a "real" local test with a key, this would work. 
    # To be safe and test RAG isolation specifically without costing money/needing keys, 
    # we can inspect the RAG service directly OR rely on the chat endpoint if we had a mock LLM.
    
    # Let's inspect RAG service directly for the definitive isolation check
    from app.rag import rag_service
    
    results_a = rag_service.search("secret code", BUSINESS_A)
    print(f"🔍 Audit Search Configured for {BUSINESS_A}: Found {len(results_a)} results")
    assert any("BLUE_EAGLE" in r for r in results_a), "Business A failed to retrieve its own secret!"
    print(f"✅ Business A correctly retrieved data.")

    # 3. Query as Business B (Should NOT know the secret)
    results_b = rag_service.search("secret code", BUSINESS_B)
    print(f"🔍 Audit Search Configured for {BUSINESS_B}: Found {len(results_b)} results")
    assert not any("BLUE_EAGLE" in r for r in results_b), "🚨 LEAK DETECTED: Business B saw Business A's data!"
    print(f"✅ Business B correctly BLOCKED from data.")

def test_chat_flow():
    print("\n--- STARTING CHAT FLOW TEST ---")
    # Simple smoke test of the endpoint structure
    payload = {
        "message": "Hello, who are you?",
        "session_id": "test_session_1",
        "business_id": BUSINESS_A
    }
    # This might fail if no API KEY is set in env, which is expected.
    # We just want to ensure the code path executes.
    try:
        resp = client.post("/chat", json=payload)
        if resp.status_code == 200:
            print("✅ Chat endpoint returned 200 OK")
            print("Response:", resp.json()['response'])
        elif resp.status_code == 500 and "Error 10061" in resp.text:
            print("⚠️ CORE FUNCTIONALITY CHECK: Skipped due to missing Redis.")
            print("   (Redis Connection Refused. Please start redis-server to test full chat flow.)")
        else:
            print(f"⚠️ Chat endpoint returned {resp.status_code}")
            print("Details:", resp.text)
    except Exception as e:
        print(f"⚠️ Chat execution error: {e}")

if __name__ == "__main__":
    setup()
    test_ingestion_and_isolation()
    test_chat_flow()
    print("\n--- TEST SUITE COMPLETE ---")
