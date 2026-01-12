import logging
from pathlib import Path

from docx import Document

from ...domain.interfaces.document_parser import IDocumentParser, ParsedContent

logger = logging.getLogger(__name__)


class DocxParser(IDocumentParser):
    """DOCX document parser using python-docx."""

    @property
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions."""
        return [".docx"]

    async def parse(self, file_path: str) -> list[ParsedContent]:
        """Parse DOCX document and extract text content."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            doc = Document(file_path)

            # Extract all paragraphs
            paragraphs: list[str] = []
            for para in doc.paragraphs:
                if para.text and para.text.strip():
                    paragraphs.append(para.text.strip())

            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text and cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        paragraphs.append(" | ".join(row_text))

            if not paragraphs:
                return []

            # Combine all text
            full_text = "\n\n".join(paragraphs)

            parsed_contents = [
                ParsedContent(
                    text=full_text,
                    metadata={"source": path.name},
                    page_number=None,
                )
            ]

            logger.info(f"Parsed DOCX: {path.name}, {len(full_text)} characters")
            return parsed_contents

        except Exception as e:
            logger.error(f"Failed to parse DOCX {file_path}: {e}")
            raise
