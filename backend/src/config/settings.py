from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "Agentic RAG API"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS
    cors_origins: list[str] = Field(default=["http://localhost:3000"])

    # Ollama Configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_embedding_model: str = "nomic-embed-text"
    ollama_llm_model: str = "llama3.2"
    ollama_timeout: int = 120

    # QDrant Configuration
    qdrant_mode: str = "local"  # "memory", "local", or "server"
    qdrant_path: str = "./qdrant_data"  # Path for local persistent storage
    qdrant_host: Optional[str] = "localhost"
    qdrant_port: Optional[int] = 6333
    qdrant_collection_name: str = "documents"

    # Document Processing
    max_file_size_mb: int = 50
    chunk_size: int = 1000
    chunk_overlap: int = 200
    supported_file_types: list[str] = Field(default=["pdf", "txt", "docx"])

    # Agent Configuration
    max_retrieval_attempts: int = 3
    max_citations: int = 5
    relevance_threshold: float = 0.7

    # Upload
    upload_dir: str = "/tmp/rag_uploads"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
