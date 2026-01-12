from abc import ABC, abstractmethod
from typing import Optional

from ..entities.document import Document


class IDocumentRepository(ABC):
    """Interface for document persistence operations."""

    @abstractmethod
    async def save(self, document: Document) -> Document:
        """Persist a document."""
        pass

    @abstractmethod
    async def get_by_id(self, document_id: str) -> Optional[Document]:
        """Retrieve document by ID."""
        pass

    @abstractmethod
    async def get_all(self, page: int = 1, limit: int = 10) -> list[Document]:
        """List all documents with pagination."""
        pass

    @abstractmethod
    async def get_total_count(self) -> int:
        """Get total document count."""
        pass

    @abstractmethod
    async def delete(self, document_id: str) -> bool:
        """Delete a document."""
        pass

    @abstractmethod
    async def update(self, document: Document) -> Document:
        """Update an existing document."""
        pass
