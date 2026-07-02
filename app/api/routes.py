"""
FastAPI route definitions.
Clean separation: routes handle HTTP concerns, business logic lives in core/.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from app.core.config import get_settings
from app.core.vector_store import VectorStore
from app.core.rag_engine import RAGEngine
from app.ingestion.loader import load_documents_from_dir
from app.ingestion.chunker import chunk_documents
from app.models.schemas import (
    QueryRequest,
    QueryResponse,
    IngestRequest,
    IngestResponse,
    HealthResponse,
)

router = APIRouter()

# Dependency injection

_vector_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


def get_rag_engine(store: VectorStore = Depends(get_vector_store)) -> RAGEngine:
    return RAGEngine(vector_store=store)


# --- Routes ---


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check(store: VectorStore = Depends(get_vector_store)):
    """Service health check. Returns vector store status and model configuration."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        version="1.0.0",
        vector_store_ready=True,
        documents_indexed=store.count,
        llm_model=settings.llm_model,
        embedding_model=settings.embedding_model,
    )


@router.post(
    "/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Ingestion"],
)
def ingest_documents(
    request: IngestRequest,
    store: VectorStore = Depends(get_vector_store),
):
    """
    Load and index maritime documents into the vector store.
    Supports .md, .txt, and .csv files from the specified directory.
    """
    settings = get_settings()

    try:
        if request.reset_collection:
            logger.warning("Resetting vector store collection")
            store.reset()

        documents = load_documents_from_dir(request.source_dir)
        if not documents:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"No supported documents found in: {request.source_dir}",
            )

        chunks = chunk_documents(documents, settings.chunk_size, settings.chunk_overlap)
        stored = store.add_chunks(chunks)

        return IngestResponse(
            status="success",
            documents_processed=len(documents),
            chunks_stored=stored,
            collection_name=settings.collection_name,
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion failed: {str(e)}",
        )


@router.post("/query", response_model=QueryResponse, tags=["Query"])
def query_knowledge_base(
    request: QueryRequest,
    engine: RAGEngine = Depends(get_rag_engine),
):
    """
    Query the maritime knowledge base using natural language.
    Returns a grounded answer with source references and relevance scores.
    """
    try:
        return engine.query(question=request.question, top_k=request.top_k)
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query failed: {str(e)}",
        )
