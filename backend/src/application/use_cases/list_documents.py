from ...domain.interfaces.document_repository import IDocumentRepository
from ..dto.document_dto import DocumentDTO, DocumentListDTO


class ListDocumentsUseCase:
    """Use case for listing documents."""

    def __init__(self, document_repository: IDocumentRepository) -> None:
        self._document_repository = document_repository

    async def execute(self, page: int = 1, limit: int = 10) -> DocumentListDTO:
        """Execute document listing."""
        documents = await self._document_repository.get_all(page=page, limit=limit)
        total = await self._document_repository.get_total_count()

        return DocumentListDTO(
            items=[DocumentDTO.from_entity(doc) for doc in documents],
            total=total,
            page=page,
            limit=limit,
        )
