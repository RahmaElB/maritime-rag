from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="Natural language question about maritime operations.",
        examples=["What are the typical ETA delays for vessels arriving at Port of Helsinki in winter?"],
    )
    top_k: Optional[int] = Field(
        default=None,
        ge=1,
        le=20,
        description="Number of context chunks to retrieve. Defaults to system setting.",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "question": "What factors affect vessel ETA accuracy in the Baltic Sea?",
                    "top_k": 5,
                }
            ]
        }
    }


class SourceChunk(BaseModel):
    content: str
    source: str
    page: Optional[int] = None
    relevance_score: float


class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceChunk]
    model_used: str
    total_tokens: int


class IngestRequest(BaseModel):
    source_dir: Optional[str] = Field(
        default="./data/sample",
        description="Directory path containing documents to ingest.",
    )
    reset_collection: bool = Field(
        default=False,
        description="If true, clears the existing vector store before ingesting.",
    )


class IngestResponse(BaseModel):
    status: str
    documents_processed: int
    chunks_stored: int
    collection_name: str


class HealthResponse(BaseModel):
    status: str
    version: str
    vector_store_ready: bool
    documents_indexed: int
    llm_model: str
    embedding_model: str
