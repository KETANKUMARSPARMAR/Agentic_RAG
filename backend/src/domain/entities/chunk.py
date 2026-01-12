import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Chunk:
    """Text chunk entity for embedding."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str = ""
    document_name: str = ""
    content: str = ""
    chunk_index: int = 0
    page_number: Optional[int] = None
    start_char: int = 0
    end_char: int = 0
    metadata: dict = field(default_factory=dict)

    def to_payload(self) -> dict:
        """Convert to vector store payload format."""
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "content": self.content,
            "chunk_index": self.chunk_index,
            "page_number": self.page_number,
            "start_char": self.start_char,
            "end_char": self.end_char,
            **self.metadata,
        }
