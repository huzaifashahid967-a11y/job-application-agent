"""
Wraps Chroma, a local vector database. It stores each chunk's embedding
alongside its text and metadata, and lets us ask "give me the k chunks
whose vectors are closest to this query vector."

Chroma persists to disk (DB_DIR) so you only need to run ingest.py once
per set of documents, not on every query.
"""
import chromadb
from config import DB_DIR, COLLECTION_NAME


def get_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},  # cosine similarity = standard for text embeddings
    )


def add_chunks(chunks: list[dict], embeddings: list[list[float]]):
    collection = get_collection()
    ids = [f"{c['source']}::{c['chunk_index']}" for c in chunks]
    documents = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for c in chunks]

    collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)


def query_collection(query_embedding: list[float], top_k: int):
    collection = get_collection()
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)
    # results is a dict of parallel lists (one sub-list per query); we only sent one query
    return [
        {"text": doc, "source": meta["source"], "chunk_index": meta["chunk_index"], "distance": dist}
        for doc, meta, dist in zip(
            results["documents"][0], results["metadatas"][0], results["distances"][0]
        )
    ]
