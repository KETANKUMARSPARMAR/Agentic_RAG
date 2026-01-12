from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class ParsedContent:
    """Parsed content from a document."""

    text: str
    metadata: dict
    page_number: Optional[int] = None


class IDocumentParser(ABC):
    """Interface for document parsing."""

    @abstractmethod
    async def parse(self, file_path: str) -> list[ParsedContent]:
        """Parse document and extract text content."""
        pass

    @property
    @abstractmethod
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions."""
        pass
