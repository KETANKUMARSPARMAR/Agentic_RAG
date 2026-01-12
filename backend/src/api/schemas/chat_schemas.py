from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CitationResponse(BaseModel):
    """Response schema for a citation."""

    document_id: str
    document_name: str
    chunk_id: str
    text_excerpt: str
    relevance_score: float
    page_number: Optional[int] = None


class QueryRequest(BaseModel):
    """Request schema for a query."""

    question: str = Field(..., min_length=1, max_length=2000)
    document_ids: Optional[list[str]] = None
    max_citations: int = Field(default=5, ge=1, le=10)


class QueryResponse(BaseModel):
    """Response schema for a query."""

    query_id: str
    question: str
    answer: str
    citations: list[CitationResponse]
    confidence_score: float
    processing_time_ms: int
    created_at: datetime


class StreamChunk(BaseModel):
    """Schema for streaming response chunk."""

    type: str  # "token", "citation", "done", "error"
    content: str
    metadata: Optional[dict] = None
