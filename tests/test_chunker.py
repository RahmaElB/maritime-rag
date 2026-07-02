"""Unit tests for the text chunking module."""
import pytest
from app.ingestion.chunker import chunk_text, chunk_documents
from app.ingestion.loader import Document


def test_short_text_not_chunked():
    text = "This is a short sentence."
    chunks = chunk_text(text, chunk_size=512, chunk_overlap=64)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_long_text_is_chunked():
    text = ("Maritime vessel operations in the Baltic Sea. " * 30).strip()
    chunks = chunk_text(text, chunk_size=100, chunk_overlap=20)
    assert len(chunks) > 1


def test_chunks_respect_size():
    text = "Word " * 500
    chunks = chunk_text(text, chunk_size=200, chunk_overlap=20)
    for chunk in chunks:
        assert len(chunk) <= 300  # allow slight overflow at word boundaries


def test_no_empty_chunks():
    text = "\n\n".join(["Paragraph content here." * 5] * 10)
    chunks = chunk_text(text, chunk_size=100, chunk_overlap=10)
    for chunk in chunks:
        assert chunk.strip() != ""


def test_chunk_documents_adds_metadata():
    docs = [
        Document(
            content="This is test maritime content about AIS signals. " * 20,
            metadata={"source": "test.md", "type": "markdown"},
        )
    ]
    chunks = chunk_documents(docs, chunk_size=100, chunk_overlap=20)
    assert len(chunks) > 0
    for chunk in chunks:
        assert "source" in chunk["metadata"]
        assert "chunk_index" in chunk["metadata"]
        assert "total_chunks" in chunk["metadata"]
