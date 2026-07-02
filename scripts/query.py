#!/usr/bin/env python3
"""
Interactive CLI for querying the knowledge base directly (no server needed).
Run: python scripts/query.py
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from loguru import logger
from app.core.vector_store import VectorStore
from app.core.rag_engine import RAGEngine


def main():
    logger.info("Initializing MaritimeRAG...")
    store = VectorStore()

    if store.count == 0:
        logger.warning("Vector store is empty. Run: python scripts/ingest.py first.")
        sys.exit(1)

    engine = RAGEngine(vector_store=store)
    logger.info(f"Ready — {store.count} chunks indexed. Type 'quit' to exit.\n")

    while True:
        try:
            question = input("Ask a maritime question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue

        print("\nSearching...\n")
        result = engine.query(question)
        print(f"Answer:\n{result.answer}\n")
        print(f"Sources ({len(result.sources)}):")
        for src in result.sources:
            print(f"  [{src.relevance_score:.2f}] {src.source} — {src.content[:80]}...")
        print(f"\n[{result.model_used} | {result.total_tokens} tokens]\n")
        print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
