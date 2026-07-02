"""
MaritimeRAG — FastAPI application entry point.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import os

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.api.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    os.makedirs("logs", exist_ok=True)
    setup_logging()
    settings = get_settings()
    logger.info(f"Starting MaritimeRAG [{settings.app_env}]")
    logger.info(f"LLM: {settings.llm_model} | Embeddings: {settings.embedding_model}")
    yield
    logger.info("Shutting down MaritimeRAG")


settings = get_settings()

app = FastAPI(
    title="MaritimeRAG",
    description=(
        "A Retrieval-Augmented Generation system for maritime operations intelligence. "
        "Indexes domain documents (AIS reports, port regulations, operational guides) and "
        "answers natural language queries with source attribution."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "MaritimeRAG",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
