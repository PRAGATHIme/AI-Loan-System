"""
ingest.py — Run this ONCE before starting the app to load policy documents into ChromaDB.

Usage:
    python ingest.py

This reads all JSON and PDF files from data/policy_docs/ and stores them
as embeddings in ChromaDB (persisted to disk at ./chroma_db/).
"""

import os
import json
import uuid
from rag.embeddings import get_embedding
from rag.vector_store import collection
from utils.chunking import chunk_text
from utils.parser import extract_text


POLICY_DIR = "data/policy_docs"


def ingest_json(filepath):
    """Ingest a JSON policy file."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = json.load(f)

    # Flatten JSON to readable text
    if isinstance(content, dict):
        text = "\n".join([f"{k}: {v}" for k, v in content.items()])
    elif isinstance(content, list):
        text = "\n".join([str(item) for item in content])
    else:
        text = str(content)

    return text


def ingest_pdf(filepath):
    """Ingest a PDF policy file."""
    with open(filepath, "rb") as f:
        text = extract_text(f)
    return text


def run_ingestion():

    print("🔍 Scanning policy documents folder...")

    if not os.path.exists(POLICY_DIR):
        print(f"❌ Directory not found: {POLICY_DIR}")
        return

    files = os.listdir(POLICY_DIR)
    if not files:
        print("❌ No files found in policy_docs/")
        return

    texts     = []
    metadatas = []
    ids       = []
    embeddings = []

    for filename in files:
        filepath = os.path.join(POLICY_DIR, filename)
        ext = os.path.splitext(filename)[1].lower()

        print(f"  📄 Processing: {filename}")

        try:
            if ext == ".json":
                raw_text = ingest_json(filepath)
            elif ext == ".pdf":
                raw_text = ingest_pdf(filepath)
            elif ext == ".txt":
                with open(filepath, "r", encoding="utf-8") as f:
                    raw_text = f.read()
            else:
                print(f"     ⚠️  Skipping unsupported file type: {ext}")
                continue

            # Chunk the text
            chunks = chunk_text(raw_text, chunk_size=500)
            print(f"     ✅ {len(chunks)} chunks created")

            for i, chunk in enumerate(chunks):
                chunk = chunk.strip()
                if not chunk:
                    continue

                doc_id    = f"{filename}_{i}_{uuid.uuid4().hex[:6]}"
                embedding = get_embedding(chunk)

                texts.append(chunk)
                metadatas.append({"type": "policy", "source": filename})
                ids.append(doc_id)
                embeddings.append(embedding)

        except Exception as e:
            print(f"     ❌ Error processing {filename}: {e}")
            continue

    if not texts:
        print("❌ No documents were ingested.")
        return

    # Add all to ChromaDB in one batch
    print(f"\n📦 Ingesting {len(texts)} chunks into ChromaDB...")

    # Add in batches of 100 to avoid memory issues
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        collection.add(
            documents=texts[i:i+batch_size],
            metadatas=metadatas[i:i+batch_size],
            ids=ids[i:i+batch_size],
            embeddings=embeddings[i:i+batch_size],
        )
        print(f"   ✅ Batch {i//batch_size + 1} ingested")

    print(f"\n🎉 Done! {len(texts)} policy chunks are now stored in ChromaDB.")
    print(f"   Total documents in collection: {collection.count()}")


if __name__ == "__main__":
    run_ingestion()