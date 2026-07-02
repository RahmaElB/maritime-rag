"""Unit tests for the document loader."""
import pytest
import tempfile
import os
from pathlib import Path
from app.ingestion.loader import load_documents_from_dir, load_markdown, load_text


def test_load_markdown(tmp_path):
    md_file = tmp_path / "test.md"
    md_file.write_text("# Test\nThis is maritime content.")
    docs = load_markdown(md_file)
    assert len(docs) == 1
    assert "maritime" in docs[0].page_content
    assert docs[0].metadata["type"] == "markdown"


def test_load_text(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Vessel ETA prediction system.")
    docs = load_text(txt_file)
    assert len(docs) == 1
    assert docs[0].metadata["type"] == "text"


def test_load_from_dir(tmp_path):
    (tmp_path / "guide.md").write_text("# AIS Guide\nVessel tracking content.")
    (tmp_path / "notes.txt").write_text("Port of Helsinki operational notes.")
    docs = load_documents_from_dir(str(tmp_path))
    assert len(docs) == 2


def test_missing_dir_raises():
    with pytest.raises(FileNotFoundError):
        load_documents_from_dir("/nonexistent/path/xyz")


def test_unsupported_files_skipped(tmp_path):
    (tmp_path / "valid.md").write_text("Valid content.")
    (tmp_path / "ignored.pdf").write_bytes(b"%PDF-1.4")
    docs = load_documents_from_dir(str(tmp_path))
    assert len(docs) == 1
