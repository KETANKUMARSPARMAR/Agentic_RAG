from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class CitationDTO:
    """Data transfer object for citation."""

    document_id: str
    document_name: str
    chunk_id: str
    text_excerpt: str
    relevance_score: float
    page_number: Optional[int] = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "chunk_id": self.chunk_id,
            "text_excerpt": self.text_excerpt,
            "relevance_score": self.relevance_score,
            "page_number": self.page_number,
        }


@dataclass
class QueryRequestDTO:
    """Data transfer object for query request."""

    question: str
    document_ids: Optional[list[str]] = None
    max_citations: int = 5


@dataclass
class QueryResponseDTO:
    """Data transfer object for query response."""

    query_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    question: str = ""
    answer: str = ""
    citations: list[CitationDTO] = field(default_factory=list)
    confidence_score: float = 0.0
    processing_time_ms: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "query_id": self.query_id,
            "question": self.question,
            "answer": self.answer,
            "citations": [c.to_dict() for c in self.citations],
            "confidence_score": self.confidence_score,
            "processing_time_ms": self.processing_time_ms,
            "created_at": self.created_at.isoformat(),
        }
