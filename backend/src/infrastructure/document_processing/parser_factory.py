from pathlib import Path
from typing import Optional

from ...domain.exceptions import UnsupportedFileTypeException
from ...domain.interfaces.document_parser import IDocumentParser
from .pdf_parser import PdfParser
from .txt_parser import TxtParser
from .docx_parser import DocxParser


class ParserFactory:
    """Factory for creating document parsers based on file type."""

    def __init__(self) -> None:
        self._parsers: list[IDocumentParser] = [
            PdfParser(),
            TxtParser(),
            DocxParser(),
        ]
        self._extension_map: dict[str, IDocumentParser] = {}

        # Build extension map
        for parser in self._parsers:
            for ext in parser.supported_extensions:
                self._extension_map[ext.lower()] = parser

    def get_parser(self, file_path: str) -> IDocumentParser:
        """Get appropriate parser for the given file."""
        extension = Path(file_path).suffix.lower()

        parser = self._extension_map.get(extension)
        if parser is None:
            supported = list(self._extension_map.keys())
            raise UnsupportedFileTypeException(extension, supported)

        return parser

    def is_supported(self, file_path: str) -> bool:
        """Check if file type is supported."""
        extension = Path(file_path).suffix.lower()
        return extension in self._extension_map

    @property
    def supported_extensions(self) -> list[str]:
        """Get all supported file extensions."""
        return list(self._extension_map.keys())
