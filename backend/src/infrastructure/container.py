import logging
from dataclasses import dataclass
from typing import Optional

from qdrant_client import QdrantClient

from ..config.settings import Settings, get_settings
from ..domain.interfaces.document_repository import IDocumentRepository
from ..domain.interfaces.embedding_service import IEmbeddingService
from ..domain.interfaces.llm_service import ILLMService
from ..domain.interfaces.vector_store import IVectorStore
from .document_processing.parser_factory import ParserFactory
from .external_services.ollama_embedding_service import OllamaEmbeddingService
from .external_services.ollama_llm_service import OllamaLLMService
from .persistence.in_memory_document_repo import InMemoryDocumentRepository
from .persistence.qdrant_vector_store import QdrantVectorStore

logger = logging.getLogger(__name__)


@dataclass
class Container:
    """Dependency injection container."""

    settings: Settings
    document_repository: IDocumentRepository
    vector_store: IVectorStore
    embedding_service: IEmbeddingService
    llm_service: ILLMService
    parser_factory: ParserFactory

    _instance: Optional["Container"] = None

    @classmethod
    async def create(cls, settings: Optional[Settings] = None) -> "Container":
        """Create and configure the container."""
        if cls._instance is not None:
            return cls._instance

        settings = settings or get_settings()
        logger.info(f"Initializing container with settings: {settings.app_name}")

        # Initialize QDrant client
        if settings.qdrant_mode == "memory":
            logger.info("Using in-memory QDrant")
            qdrant_client = QdrantClient(":memory:")
        elif settings.qdrant_mode == "local":
            logger.info(f"Using local QDrant storage at: {settings.qdrant_path}")
            qdrant_client = QdrantClient(path=settings.qdrant_path)
        else:
            logger.info(f"Connecting to QDrant at {settings.qdrant_host}:{settings.qdrant_port}")
            qdrant_client = QdrantClient(
                host=settings.qdrant_host,
                port=settings.qdrant_port,
            )

        # Create embedding service first (needed for dimension)
        embedding_service = OllamaEmbeddingService(
            base_url=settings.ollama_base_url,
            model=settings.ollama_embedding_model,
        )

        # Create vector store with correct dimension
        vector_store = QdrantVectorStore(
            client=qdrant_client,
            collection_name=settings.qdrant_collection_name,
            embedding_dimension=embedding_service.embedding_dimension,
        )

        # Initialize vector store (create collection)
        await vector_store.initialize()

        # Create other services
        document_repository = InMemoryDocumentRepository()

        llm_service = OllamaLLMService(
            base_url=settings.ollama_base_url,
            model=settings.ollama_llm_model,
            timeout=settings.ollama_timeout,
        )

        parser_factory = ParserFactory()

        cls._instance = cls(
            settings=settings,
            document_repository=document_repository,
            vector_store=vector_store,
            embedding_service=embedding_service,
            llm_service=llm_service,
            parser_factory=parser_factory,
        )

        logger.info("Container initialized successfully")
        return cls._instance

    @classmethod
    def get_instance(cls) -> Optional["Container"]:
        """Get existing container instance."""
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Reset container (useful for testing)."""
        cls._instance = None
