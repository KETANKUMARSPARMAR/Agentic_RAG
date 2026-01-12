from typing import Optional

from ...domain.entities.document import Document
from ...domain.interfaces.document_repository import IDocumentRepository


class InMemoryDocumentRepository(IDocumentRepository):
    """In-memory implementation of document repository."""

    def __init__(self) -> None:
        self._documents: dict[str, Document] = {}

    async def save(self, document: Document) -> Document:
        """Persist a document."""
        self._documents[document.id] = document
        return document

    async def get_by_id(self, document_id: str) -> Optional[Document]:
        """Retrieve document by ID."""
        return self._documents.get(document_id)

    async def get_all(self, page: int = 1, limit: int = 10) -> list[Document]:
        """List all documents with pagination."""
        documents = list(self._documents.values())
        # Sort by created_at descending (newest first)
        documents.sort(key=lambda d: d.created_at, reverse=True)

        start = (page - 1) * limit
        end = start + limit
        return documents[start:end]

    async def get_total_count(self) -> int:
        """Get total document count."""
        return len(self._documents)

    async def delete(self, document_id: str) -> bool:
        """Delete a document."""
        if document_id in self._documents:
            del self._documents[document_id]
            return True
        return False

    async def update(self, document: Document) -> Document:
        """Update an existing document."""
        self._documents[document.id] = document
        return document
