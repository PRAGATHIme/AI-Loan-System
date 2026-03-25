import chromadb
from config import COLLECTION_NAME

# PersistentClient saves ChromaDB to disk under data/chroma_db/
# This means ingest.py only needs to be run ONCE.
# The old chromadb.Client() was in-memory and reset on every app restart,
# leaving the vector store empty and breaking RAG completely.
client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}  # cosine distance suits sentence-transformer embeddings
)


def add_documents(texts, metadatas, ids, embeddings):
    collection.add(
        documents=texts,
        metadatas=metadatas,
        ids=ids,
        embeddings=embeddings
    )