import logging
import os
from pathlib import Path

from ...config.settings import Settings
from ...domain.entities.document import Document
from ...domain.exceptions import DocumentProcessingException
from ...domain.interfaces.document_repository import IDocumentRepository
from ...domain.interfaces.embedding_service import IEmbeddingService
from ...domain.interfaces.vector_store import IVectorStore
from ..dto.document_dto import DocumentDTO
from ..services.chunking_service import ChunkingService
from ...infrastructure.document_processing.parser_factory import ParserFactory

logger = logging.getLogger(__name__)


class IngestDocumentUseCase:
    """Use case for ingesting and processing documents."""

    def __init__(
        self,
        document_repository: IDocumentRepository,
        vector_store: IVectorStore,
        embedding_service: IEmbeddingService,
        parser_factory: ParserFactory,
        settings: Settings,
    ) -> None:
        self._document_repository = document_repository
        self._vector_store = vector_store
        self._embedding_service = embedding_service
        self._parser_factory = parser_factory
        self._settings = settings
        self._chunking_service = ChunkingService(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )

    async def execute(
        self,
        file_path: str,
        filename: str,
    ) -> DocumentDTO:
        """Execute document ingestion."""
        path = Path(file_path)
        file_size = path.stat().st_size
        file_type = path.suffix.lower().lstrip(".")

        # Create document entity
        document = Document(
            filename=filename,
            file_type=file_type,
            file_size=file_size,
        )

        # Save document (pending status)
        await self._document_repository.save(document)
        logger.info(f"Created document record: {document.id}")

        try:
            # Mark as processing
            document.mark_processing()
            await self._document_repository.update(document)

            # Parse document
            parser = self._parser_factory.get_parser(file_path)
            parsed_contents = await parser.parse(file_path)

            if not parsed_contents:
                raise DocumentProcessingException(document.id, "No content extracted from document")

            # Chunk content
            chunks = self._chunking_service.chunk_content(
                parsed_contents=parsed_contents,
                document_id=document.id,
                document_name=filename,
            )
            logger.info(f"Created {len(chunks)} chunks for document {document.id}")

            # Generate embeddings
            chunk_texts = [chunk.content for chunk in chunks]
            embeddings = await self._embedding_service.embed_documents(chunk_texts)
            logger.info(f"Generated {len(embeddings)} embeddings")

            # Store in vector database
            chunk_ids = [chunk.id for chunk in chunks]
            payloads = [chunk.to_payload() for chunk in chunks]
            await self._vector_store.upsert(
                ids=chunk_ids,
                vectors=embeddings,
                payloads=payloads,
            )
            logger.info(f"Stored vectors in QDrant")

            # Mark as completed
            document.mark_completed(chunk_count=len(chunks))
            await self._document_repository.update(document)

            return DocumentDTO.from_entity(document)

        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            document.mark_failed(str(e))
            await self._document_repository.update(document)
            raise DocumentProcessingException(document.id, str(e))

        finally:
            # Clean up uploaded file
            try:
                if path.exists():
                    os.remove(file_path)
            except Exception as e:
                logger.warning(f"Failed to clean up file {file_path}: {e}")
