from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    """Response schema for a document."""

    id: str
    filename: str
    file_type: str
    file_size: int
    status: str
    chunk_count: int
    created_at: datetime
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    """Response schema for document upload."""

    id: str
    filename: str
    status: str
    message: str


class DocumentListResponse(BaseModel):
    """Response schema for document list."""

    items: list[DocumentResponse]
    total: int
    page: int
    limit: int
    has_more: bool
