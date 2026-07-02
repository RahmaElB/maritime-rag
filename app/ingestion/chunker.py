"""
Text chunking with overlap for optimal retrieval performance.
Uses a recursive character splitter strategy matching LangChain's approach,
implemented cleanly without tight coupling to the LangChain Document type.
"""
from loguru import logger
from app.ingestion.loader import Document


def chunk_text(text: str, chunk_size: int = 512, chunk_overlap: int = 64) -> list[str]:
    """
    Split text into overlapping chunks.
    Tries to split on paragraph breaks first, then sentences, then characters.
    """
    if len(text) <= chunk_size:
        return [text.strip()] if text.strip() else []

    # Attempt semantic splits in order of preference
    separators = ["\n\n", "\n", ". ", " ", ""]

    for sep in separators:
        if sep in text:
            parts = text.split(sep)
            chunks = []
            current = ""
            for part in parts:
                candidate = current + (sep if current else "") + part
                if len(candidate) <= chunk_size:
                    current = candidate
                else:
                    if current.strip():
                        chunks.append(current.strip())
                    # carry overlap into next chunk
                    overlap_text = current[-chunk_overlap:] if chunk_overlap > 0 else ""
                    current = overlap_text + (sep if overlap_text else "") + part
            if current.strip():
                chunks.append(current.strip())
            return [c for c in chunks if len(c) >= 20]  # filter noise

    # Fallback: hard character split
    return [
        text[i : i + chunk_size].strip()
        for i in range(0, len(text), chunk_size - chunk_overlap)
        if text[i : i + chunk_size].strip()
    ]


def chunk_documents(
    documents: list[Document], chunk_size: int = 512, chunk_overlap: int = 64
) -> list[dict]:
    """
    Chunk a list of Documents into retrievable units.
    Returns list of dicts with 'content' and 'metadata' keys.
    """
    chunks = []
    for doc in documents:
        doc_chunks = chunk_text(doc.page_content, chunk_size, chunk_overlap)
        for i, chunk in enumerate(doc_chunks):
            chunks.append(
                {
                    "content": chunk,
                    "metadata": {
                        **doc.metadata,
                        "chunk_index": i,
                        "total_chunks": len(doc_chunks),
                    },
                }
            )

    logger.info(
        f"Chunked {len(documents)} documents into {len(chunks)} chunks "
        f"(size={chunk_size}, overlap={chunk_overlap})"
    )
    return chunks
