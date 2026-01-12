import logging

from ...domain.exceptions import DocumentNotFoundException
from ...domain.interfaces.document_repository import IDocumentRepository
from ...domain.interfaces.vector_store import IVectorStore

logger = logging.getLogger(__name__)


class DeleteDocumentUseCase:
    """Use case for deleting documents."""

    def __init__(
        self,
        document_repository: IDocumentRepository,
        vector_store: IVectorStore,
    ) -> None:
        self._document_repository = document_repository
        self._vector_store = vector_store

    async def execute(self, document_id: str) -> None:
        """Execute document deletion."""
        # Check document exists
        document = await self._document_repository.get_by_id(document_id)
        if document is None:
            raise DocumentNotFoundException(document_id)

        # Delete from vector store first
        await self._vector_store.delete_by_document_id(document_id)
        logger.info(f"Deleted vectors for document: {document_id}")

        # Delete document record
        await self._document_repository.delete(document_id)
        logger.info(f"Deleted document: {document_id}")
