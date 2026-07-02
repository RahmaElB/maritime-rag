"""
ChromaDB vector store abstraction.
Handles embedding generation via OpenAI and persistence to disk.
"""
import chromadb
from chromadb.utils import embedding_functions
from loguru import logger
from app.core.config import get_settings


class VectorStore:
    """
    Wraps ChromaDB with OpenAI embeddings.
    Persistent by default — survives container restarts.
    """

    def __init__(self):
        settings = get_settings()
        self._settings = settings

        self._client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

        self._embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key=settings.openai_api_key,
            model_name=settings.embedding_model,
        )

        self._collection = self._client.get_or_create_collection(
            name=settings.collection_name,
            embedding_function=self._embedding_fn,
            metadata={"hnsw:space": "cosine"},  # cosine similarity for semantic search
        )
        logger.info(
            f"Vector store ready — collection '{settings.collection_name}' "
            f"with {self._collection.count()} documents"
        )

    def add_chunks(self, chunks: list[dict]) -> int:
        """Add chunked documents to the collection."""
        if not chunks:
            return 0

        ids = [f"chunk_{i}_{hash(c['content']) & 0xFFFFFF}" for i, c in enumerate(chunks)]
        contents = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        # Batch in groups of 100 to avoid API rate limits
        batch_size = 100
        total_added = 0
        for start in range(0, len(chunks), batch_size):
            end = min(start + batch_size, len(chunks))
            self._collection.add(
                ids=ids[start:end],
                documents=contents[start:end],
                metadatas=metadatas[start:end],
            )
            total_added += end - start
            logger.debug(f"Indexed batch {start}–{end}")

        logger.info(f"Added {total_added} chunks to vector store")
        return total_added

    def query(self, text: str, top_k: int | None = None) -> list[dict]:
        """
        Semantic similarity search.
        Returns list of dicts with 'content', 'metadata', 'distance'.
        """
        k = top_k or self._settings.top_k_results
        results = self._collection.query(
            query_texts=[text],
            n_results=min(k, self._collection.count() or 1),
            include=["documents", "metadatas", "distances"],
        )

        hits = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            hits.append(
                {
                    "content": doc,
                    "metadata": meta,
                    "relevance_score": round(1 - dist, 4),  # convert distance → score
                }
            )
        return hits

    def reset(self) -> None:
        """Delete and recreate the collection."""
        self._client.delete_collection(self._settings.collection_name)
        self._collection = self._client.get_or_create_collection(
            name=self._settings.collection_name,
            embedding_function=self._embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )
        logger.warning("Vector store collection reset")

    @property
    def count(self) -> int:
        return self._collection.count()
