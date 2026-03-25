# view_vectordb.py
# Run with: python view_vectordb.py

import chromadb
import sys

# ── CONFIG — must match your config.py ───────────────────────
CHROMA_PATH     = "data/chroma_db"
COLLECTION_NAME = "loan_db"   # change to your COLLECTION_NAME
# ─────────────────────────────────────────────────────────────


def view_collection():

    try:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
    except Exception as e:
        print(f"ERROR: Could not open ChromaDB at '{CHROMA_PATH}': {e}")
        sys.exit(1)

    # List all collections
    all_collections = client.list_collections()
    print(f"\n{'='*60}")
    print(f"  ChromaDB at: {CHROMA_PATH}")
    print(f"  Collections found: {len(all_collections)}")
    for c in all_collections:
        print(f"    - {c.name}")
    print(f"{'='*60}\n")

    try:
        col = client.get_collection(COLLECTION_NAME)
    except Exception:
        print(f"ERROR: Collection '{COLLECTION_NAME}' not found.")
        print("Have you run ingest.py yet?")
        sys.exit(1)

    total = col.count()
    print(f"Collection : {COLLECTION_NAME}")
    print(f"Total chunks stored: {total}")

    if total == 0:
        print("\nCollection is EMPTY. Run ingest.py first.")
        return

    print(f"\n{'='*60}")
    print("  BREAKDOWN BY SOURCE FILE")
    print(f"{'='*60}")

    # Get all items
    all_data = col.get(include=["documents", "metadatas"])
    docs      = all_data["documents"]
    metas     = all_data["metadatas"]

    # Group by source
    sources = {}
    for doc, meta in zip(docs, metas):
        src = meta.get("source", "unknown")
        if src not in sources:
            sources[src] = []
        sources[src].append(doc)

    for src, chunks in sources.items():
        print(f"\n  📄 {src}  ({len(chunks)} chunks)")

    print(f"\n{'='*60}")
    print("  SAMPLE CHUNKS (first 3)")
    print(f"{'='*60}")

    for i, (doc, meta) in enumerate(zip(docs[:3], metas[:3])):
        print(f"\n  Chunk {i+1}")
        print(f"  Source : {meta.get('source', 'N/A')}")
        print(f"  Type   : {meta.get('type', 'N/A')}")
        print(f"  Text   :\n    {doc[:300].strip()}")
        print(f"  {'─'*50}")

    # Test query
    print(f"\n{'='*60}")
    print("  TEST RETRIEVAL")
    print(f"{'='*60}")

    test_queries = [
        "home loan eligibility",
        "minimum credit score",
        "income requirement personal loan"
    ]

    try:
        from rag.embeddings import get_embedding

        for query in test_queries:
            embedding = get_embedding(query)
            results   = col.query(
                query_embeddings=[embedding],
                n_results=1,
                where={"type": "policy"}
            )
            top_doc   = results["documents"][0][0] if results["documents"][0] else "No result"
            top_score = results["distances"][0][0] if results["distances"][0] else None

            print(f"\n  Query : \"{query}\"")
            print(f"  Score : {top_score:.4f}  (lower = more similar)")
            print(f"  Match : {top_doc[:200].strip()}")

    except Exception as e:
        print(f"  Skipping test retrieval: {e}")

    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    view_collection()