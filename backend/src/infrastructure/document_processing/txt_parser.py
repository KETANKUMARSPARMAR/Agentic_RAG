import logging
from pathlib import Path

from ...domain.interfaces.document_parser import IDocumentParser, ParsedContent

logger = logging.getLogger(__name__)


class TxtParser(IDocumentParser):
    """Plain text document parser."""

    @property
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions."""
        return [".txt", ".md", ".markdown"]

    async def parse(self, file_path: str) -> list[ParsedContent]:
        """Parse text document and extract content."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            # Try multiple encodings
            text = None
            for encoding in ["utf-8", "latin-1", "cp1252"]:
                try:
                    text = path.read_text(encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue

            if text is None:
                raise ValueError(f"Could not decode file with any supported encoding")

            if not text.strip():
                return []

            parsed_contents = [
                ParsedContent(
                    text=text.strip(),
                    metadata={"source": path.name},
                    page_number=None,
                )
            ]

            logger.info(f"Parsed text file: {path.name}, {len(text)} characters")
            return parsed_contents

        except Exception as e:
            logger.error(f"Failed to parse text file {file_path}: {e}")
            raise
