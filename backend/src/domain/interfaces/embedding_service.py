from abc import ABC, abstractmethod


class IEmbeddingService(ABC):
    """Interface for text embedding generation."""

    @abstractmethod
    async def embed_query(self, text: str) -> list[float]:
        """Generate embedding for a query."""
        pass

    @abstractmethod
    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple documents."""
        pass

    @property
    @abstractmethod
    def embedding_dimension(self) -> int:
        """Return the dimension of embeddings."""
        pass
