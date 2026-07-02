from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")

    # OpenAI
    openai_api_key: str = Field(default="sk-placeholder")

    # Vector store
    chroma_persist_dir: str = Field(default="./chroma_db")
    collection_name: str = Field(default="maritime_docs")

    # LLM
    llm_model: str = Field(default="gpt-4o-mini")
    embedding_model: str = Field(default="text-embedding-3-small")
    max_tokens: int = Field(default=1024)
    temperature: float = Field(default=0.2)

    # Retrieval
    top_k_results: int = Field(default=5)
    chunk_size: int = Field(default=512)
    chunk_overlap: int = Field(default=64)

    model_config = {"env_file": ".env", "case_sensitive": False}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
