import os
import redis
from app.config import settings

def clean():
    print("--- Cleaning System State ---")
    
    # 1. Clear Redis (Memory)
    try:
        r = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        r.flushdb()
        print("[OK] Redis memory flushed (Conversation History cleared).")
    except Exception as e:
        print(f"[WARN] Redis clean failed: {e}")

    # 2. Clear RAG (Knowledge)
    rag_files = ["faiss_index.bin", "metadata.pkl"]
    for f in rag_files:
        if os.path.exists(f):
            try:
                os.remove(f)
                print(f"[OK] Deleted {f}")
            except Exception as e:
                print(f"[ERR] Could not delete {f}: {e}")
        else:
            print(f"[INFO] {f} not found (Knowledge Base is empty).")

    print("\n--- System Cleaned ---")

if __name__ == "__main__":
    clean()
