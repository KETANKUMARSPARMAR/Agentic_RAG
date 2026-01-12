from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from ...domain.entities.document import Document, DocumentStatus


@dataclass
class DocumentDTO:
    """Data transfer object for document."""

    id: str
    filename: str
    file_type: str
    file_size: int
    status: str
    chunk_count: int
    created_at: datetime
    processed_at: Optional[datetime]
    error_message: Optional[str]

    @classmethod
    def from_entity(cls, document: Document) -> "DocumentDTO":
        """Create DTO from domain entity."""
        return cls(
            id=document.id,
            filename=document.filename,
            file_type=document.file_type,
            file_size=document.file_size,
            status=document.status.value,
            chunk_count=document.chunk_count,
            created_at=document.created_at,
            processed_at=document.processed_at,
            error_message=document.error_message,
        )

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "status": self.status,
            "chunk_count": self.chunk_count,
            "created_at": self.created_at.isoformat(),
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "error_message": self.error_message,
        }


@dataclass
class DocumentListDTO:
    """Data transfer object for paginated document list."""

    items: list[DocumentDTO]
    total: int
    page: int
    limit: int

    @property
    def has_more(self) -> bool:
        """Check if there are more pages."""
        return (self.page * self.limit) < self.total

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "items": [item.to_dict() for item in self.items],
            "total": self.total,
            "page": self.page,
            "limit": self.limit,
            "has_more": self.has_more,
        }
