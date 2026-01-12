import logging
from pathlib import Path

from pypdf import PdfReader

from ...domain.interfaces.document_parser import IDocumentParser, ParsedContent

logger = logging.getLogger(__name__)


class PdfParser(IDocumentParser):
    """PDF document parser using pypdf."""

    @property
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions."""
        return [".pdf"]

    async def parse(self, file_path: str) -> list[ParsedContent]:
        """Parse PDF document and extract text content."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        parsed_contents: list[ParsedContent] = []

        try:
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)

            for page_num, page in enumerate(reader.pages, start=1):
                text = page.extract_text()
                if text and text.strip():
                    parsed_contents.append(
                        ParsedContent(
                            text=text.strip(),
                            metadata={
                                "source": path.name,
                                "total_pages": total_pages,
                            },
                            page_number=page_num,
                        )
                    )

            logger.info(f"Parsed PDF: {path.name}, {len(parsed_contents)} pages with text")
            return parsed_contents

        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {e}")
            raise
