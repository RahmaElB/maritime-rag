#!/usr/bin/env python3
"""
Standalone ingestion script — alternative to calling the API endpoint.
Run: python scripts/ingest.py --source-dir ./data/sample --reset
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from loguru import logger
from app.core.config import get_settings
from app.core.vector_store import VectorStore
from app.ingestion.loader import load_documents_from_dir
from app.ingestion.chunker import chunk_documents


def main():
    parser = argparse.ArgumentParser(description="Ingest maritime documents into ChromaDB")
    parser.add_argument("--source-dir", default="./data/sample", help="Document source directory")
    parser.add_argument("--reset", action="store_true", help="Reset collection before ingesting")
    args = parser.parse_args()

    settings = get_settings()
    logger.info(f"Source: {args.source_dir}")
    logger.info(f"Collection: {settings.collection_name}")

    store = VectorStore()

    if args.reset:
        logger.warning("Resetting existing collection")
        store.reset()

    documents = load_documents_from_dir(args.source_dir)
    logger.info(f"Loaded {len(documents)} documents")

    chunks = chunk_documents(documents, settings.chunk_size, settings.chunk_overlap)
    logger.info(f"Created {len(chunks)} chunks")

    stored = store.add_chunks(chunks)
    logger.success(f"Ingestion complete — {stored} chunks stored in '{settings.collection_name}'")


if __name__ == "__main__":
    main()
