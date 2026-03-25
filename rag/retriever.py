from rag.embeddings import get_embedding
from rag.vector_store import collection
from config import SIMILARITY_THRESHOLD


def retrieve(query, filter_type=None):

    # Guard: if collection is empty, return None immediately
    # (avoids cryptic ChromaDB errors when ingest hasn't been run yet)
    if collection.count() == 0:
        print("WARNING: ChromaDB collection is empty. Run ingest.py first.")
        return None

    query_embedding = get_embedding(query)

    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(3, collection.count()),  # don't request more than available
            where={"type": filter_type} if filter_type else None
        )
    except Exception as e:
        print(f"WARNING: ChromaDB query failed: {e}")
        return None

    docs   = results["documents"][0]
    # With cosine space, ChromaDB returns distances where:
    #   0.0 = identical  |  1.0 = completely different
    # So we keep docs with distance <= threshold (LOWER is MORE similar).
    # The original code used >= which was BACKWARDS — keeping worst matches.
    scores = results["distances"][0] if "distances" in results else [0.0] * len(docs)

    filtered_docs = []
    for doc, score in zip(docs, scores):
        if score <= SIMILARITY_THRESHOLD:
            filtered_docs.append(doc)

    if not filtered_docs:
        # Fallback: return top result even if below threshold
        # so the LLM always has something to work with
        if docs:
            print(f"WARNING: No docs passed similarity threshold ({SIMILARITY_THRESHOLD}). "
                  f"Returning top result anyway (score={scores[0]:.3f}).")
            return [docs[0]]
        return None

    return filtered_docs