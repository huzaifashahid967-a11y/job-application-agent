"""
Chunking: why it exists.

LLMs and embedding models have limited context. RAG works by breaking your
documents into small overlapping pieces ("chunks"), embedding each one, and
later retrieving only the few chunks relevant to a given question — instead
of stuffing the entire document into every prompt.

We chunk by TOKEN count (not characters/words) because that's what the
embedding model and LLM actually consume, so it gives predictable chunk sizes.
"""
import tiktoken
from config import CHUNK_SIZE_TOKENS, CHUNK_OVERLAP_TOKENS

_encoder = tiktoken.get_encoding("cl100k_base")


def chunk_text(text: str, source: str) -> list[dict]:
    """
    Split text into overlapping token-based chunks.

    Returns a list of dicts: {"text": ..., "source": ..., "chunk_index": ...}
    Overlap matters: without it, a sentence that straddles a chunk boundary
    gets split and loses meaning in both halves.
    """
    tokens = _encoder.encode(text)
    chunks = []
    start = 0
    idx = 0

    while start < len(tokens):
        end = min(start + CHUNK_SIZE_TOKENS, len(tokens))
        chunk_tokens = tokens[start:end]
        chunk_str = _encoder.decode(chunk_tokens)
        chunks.append({
            "text": chunk_str,
            "source": source,
            "chunk_index": idx,
        })
        idx += 1
        if end == len(tokens):
            break
        start = end - CHUNK_OVERLAP_TOKENS  # step forward, but re-cover the overlap

    return chunks
