from typing import Optional

from ...domain.entities.chunk import Chunk
from ...domain.interfaces.document_parser import ParsedContent


class ChunkingService:
    """Service for splitting text into chunks."""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def chunk_content(
        self,
        parsed_contents: list[ParsedContent],
        document_id: str,
        document_name: str,
    ) -> list[Chunk]:
        """Split parsed content into chunks."""
        chunks: list[Chunk] = []
        chunk_index = 0

        for content in parsed_contents:
            text_chunks = self._split_text(content.text)

            for i, text in enumerate(text_chunks):
                chunk = Chunk(
                    document_id=document_id,
                    document_name=document_name,
                    content=text,
                    chunk_index=chunk_index,
                    page_number=content.page_number,
                    start_char=i * (self._chunk_size - self._chunk_overlap),
                    end_char=min(
                        (i + 1) * self._chunk_size - i * self._chunk_overlap,
                        len(content.text),
                    ),
                    metadata=content.metadata,
                )
                chunks.append(chunk)
                chunk_index += 1

        return chunks

    def _split_text(self, text: str) -> list[str]:
        """Split text into overlapping chunks."""
        if len(text) <= self._chunk_size:
            return [text]

        chunks: list[str] = []
        start = 0

        while start < len(text):
            end = start + self._chunk_size

            # Try to find a good break point (sentence or paragraph end)
            if end < len(text):
                # Look for paragraph break
                para_break = text.rfind("\n\n", start, end)
                if para_break > start + self._chunk_size // 2:
                    end = para_break + 2
                else:
                    # Look for sentence break
                    for sep in [". ", "! ", "? ", "\n"]:
                        sent_break = text.rfind(sep, start, end)
                        if sent_break > start + self._chunk_size // 2:
                            end = sent_break + len(sep)
                            break

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(chunk_text)

            # Move start position with overlap
            start = end - self._chunk_overlap
            if start >= len(text):
                break

        return chunks
