"""
Run this whenever you add/update files in data/ (your CV, project write-ups,
job postings you're considering, etc).

Pipeline: load files -> chunk -> embed -> store in Chroma.
This is the "R" (retrieval index build) half of RAG — it happens offline,
before any question is asked.
"""
from config import DATA_DIR
from rag.loaders import load_all_documents
from rag.chunking import chunk_text
from rag.embeddings import embed_texts
from rag.vector_store import add_chunks

def main():
    print(f"Loading documents from {DATA_DIR} ...")
    docs = load_all_documents(DATA_DIR)
    if not docs:
        print("No .pdf/.txt/.md files found in data/. Add some and re-run.")
        return

    all_chunks = []
    for filename, text in docs:
        chunks = chunk_text(text, source=filename)
        print(f"  {filename}: {len(chunks)} chunks")
        all_chunks.extend(chunks)

    print(f"Embedding {len(all_chunks)} chunks ...")
    texts = [c["text"] for c in all_chunks]

    # Batch in groups of 100 to stay well under API request limits
    BATCH = 100
    for i in range(0, len(texts), BATCH):
        batch_chunks = all_chunks[i:i + BATCH]
        batch_texts = texts[i:i + BATCH]
        batch_embeddings = embed_texts(batch_texts)
        add_chunks(batch_chunks, batch_embeddings)
        print(f"  stored {i + len(batch_chunks)}/{len(texts)}")

    print("Done. Vector store ready — run query.py to ask questions.")


if __name__ == "__main__":
    main()
