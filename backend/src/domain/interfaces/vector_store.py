from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class VectorSearchResult:
    """Result from vector similarity search."""

    id: str
    score: float
    payload: dict


class IVectorStore(ABC):
    """Interface for vector storage operations."""

    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the vector store (create collection if needed)."""
        pass

    @abstractmethod
    async def upsert(
        self,
        ids: list[str],
        vectors: list[list[float]],
        payloads: list[dict],
    ) -> None:
        """Insert or update vectors with payloads."""
        pass

    @abstractmethod
    async def search(
        self,
        query_vector: list[float],
        limit: int = 10,
        filter_document_ids: Optional[list[str]] = None,
    ) -> list[VectorSearchResult]:
        """Search for similar vectors."""
        pass

    @abstractmethod
    async def delete_by_document_id(self, document_id: str) -> None:
        """Delete all vectors for a specific document."""
        pass

    @abstractmethod
    async def get_collection_info(self) -> dict:
        """Get information about the collection."""
        pass
