from rag.vector_store import query_collection

TOP_K = 6


def retrieve_cv(question: str):
    from rag.embeddings import embed_query

    embedding = embed_query(question)
    results = query_collection(embedding, TOP_K)

    context = []

    for r in results:
        context.append(
            {
                "source": r["source"],
                "text": r["text"],
                "chunk": r["chunk_index"],
            }
        )
    return context
