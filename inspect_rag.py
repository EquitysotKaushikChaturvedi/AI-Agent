from app.rag import rag_service
import sys

def inspect(business_id=None):
    print("--- RAG METADATA INSPECTOR ---")
    total = rag_service.index.ntotal
    print(f"Total Vectors stored: {total}")
    
    if total == 0:
        print("Index is empty.")
        return

    print("\n[Metadata Sample]")
    found_count = 0
    for i in range(total):
        meta = rag_service.metadata.get(i, {})
        bid = meta.get('business_id', 'UNKNOWN')
        
        if business_id and bid != business_id:
            continue
            
        found_count += 1
        source = meta.get('source_name', 'N/A')
        text_snippet = meta.get('text', '')[:50].replace('\n', ' ')
        print(f"ID: {i} | Business: {bid} | Source: {source} | Content: {text_snippet}...")
        
        if found_count >= 20:
            print("\n... (Truncated to first 20 matches) ...")
            break
    
    if business_id and found_count == 0:
        print(f"No records found for business_id: {business_id}")

if __name__ == "__main__":
    target_business = sys.argv[1] if len(sys.argv) > 1 else None
    inspect(target_business)
