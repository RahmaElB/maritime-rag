"""
Document loader for maritime knowledge base.
Supports Markdown, plain text, and CSV files.
"""
import os
from pathlib import Path
from typing import Generator
from loguru import logger
import pandas as pd


class Document:
    """Simple document container with content and metadata."""

    def __init__(self, content: str, metadata: dict):
        self.page_content = content
        self.metadata = metadata


def load_markdown(path: Path) -> list[Document]:
    """Load a markdown file as a single document."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return [Document(content=content, metadata={"source": str(path), "type": "markdown"})]


def load_text(path: Path) -> list[Document]:
    """Load a plain text file."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return [Document(content=content, metadata={"source": str(path), "type": "text"})]


def load_csv_as_text(path: Path) -> list[Document]:
    """
    Load a CSV file and convert each row into a readable text document.
    Useful for AIS event logs, port call records, or vessel schedules.
    """
    df = pd.read_csv(path)
    docs = []
    for idx, row in df.iterrows():
        content = "\n".join(f"{col}: {val}" for col, val in row.items() if pd.notna(val))
        docs.append(
            Document(
                content=content,
                metadata={"source": str(path), "type": "csv_row", "row_index": idx},
            )
        )
    logger.info(f"Loaded {len(docs)} rows from {path.name}")
    return docs


def load_documents_from_dir(source_dir: str) -> list[Document]:
    """
    Recursively load all supported files from a directory.
    Supported: .md, .txt, .csv
    """
    source_path = Path(source_dir)
    if not source_path.exists():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")

    documents: list[Document] = []
    loaders = {".md": load_markdown, ".txt": load_text, ".csv": load_csv_as_text}

    for file_path in sorted(source_path.rglob("*")):
        suffix = file_path.suffix.lower()
        if suffix in loaders and file_path.is_file():
            logger.info(f"Loading: {file_path.name}")
            try:
                docs = loaders[suffix](file_path)
                documents.extend(docs)
            except Exception as e:
                logger.warning(f"Failed to load {file_path.name}: {e}")

    logger.info(f"Total documents loaded: {len(documents)}")
    return documents
