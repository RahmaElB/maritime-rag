"""
RAG engine — retrieves context from the vector store, builds a grounded prompt,
and queries the LLM. Structured to be testable and swappable.
"""
from openai import OpenAI
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings
from app.core.vector_store import VectorStore
from app.models.schemas import QueryResponse, SourceChunk


SYSTEM_PROMPT = """You are MaritimeAI, an expert assistant specializing in maritime operations,
vessel traffic management, AIS (Automatic Identification System) data, port logistics, and
Baltic Sea shipping. You have deep knowledge of Finnish maritime infrastructure, including
Fintraffic's vessel traffic services (VTS).

Answer questions using ONLY the provided context. If the context does not contain enough
information to answer confidently, say so clearly rather than guessing. Be precise, factual,
and concise. When relevant, cite specific figures or vessel names from the context.

Context:
{context}
"""

USER_PROMPT = """Question: {question}

Answer based strictly on the context above. If the answer is not in the context, state that
the available documentation does not cover this topic."""


class RAGEngine:
    """
    Retrieval-Augmented Generation engine.
    Separates retrieval logic from generation logic for clean architecture.
    """

    def __init__(self, vector_store: VectorStore):
        self._store = vector_store
        self._settings = get_settings()
        self._client = OpenAI(api_key=self._settings.openai_api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def _call_llm(self, system: str, user: str) -> tuple[str, int]:
        """Call OpenAI with retry logic. Returns (answer, total_tokens)."""
        response = self._client.chat.completions.create(
            model=self._settings.llm_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=self._settings.max_tokens,
            temperature=self._settings.temperature,
        )
        answer = response.choices[0].message.content.strip()
        tokens = response.usage.total_tokens
        return answer, tokens

    def query(self, question: str, top_k: int | None = None) -> QueryResponse:
        """
        Full RAG pipeline:
        1. Embed the question and retrieve top-k context chunks
        2. Build a grounded prompt
        3. Generate answer with the LLM
        4. Return structured response with sources
        """
        logger.info(f"RAG query: '{question[:80]}...'")

        # Step 1: Retrieve
        hits = self._store.query(text=question, top_k=top_k)
        if not hits:
            logger.warning("No context retrieved — answering from base knowledge")

        # Step 2: Build context block
        context_block = "\n\n---\n\n".join(
            f"[Source: {h['metadata'].get('source', 'unknown')}]\n{h['content']}"
            for h in hits
        )

        # Step 3: Generate
        system_msg = SYSTEM_PROMPT.format(context=context_block or "No context available.")
        user_msg = USER_PROMPT.format(question=question)
        answer, tokens = self._call_llm(system_msg, user_msg)

        logger.info(f"Answer generated ({tokens} tokens used)")

        # Step 4: Build response
        sources = [
            SourceChunk(
                content=h["content"][:300] + ("..." if len(h["content"]) > 300 else ""),
                source=h["metadata"].get("source", "unknown"),
                page=h["metadata"].get("chunk_index"),
                relevance_score=h["relevance_score"],
            )
            for h in hits
        ]

        return QueryResponse(
            question=question,
            answer=answer,
            sources=sources,
            model_used=self._settings.llm_model,
            total_tokens=tokens,
        )
