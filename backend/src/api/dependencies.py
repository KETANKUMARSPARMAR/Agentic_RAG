from fastapi import Depends, Request

from ..agents.graph import create_rag_agent
from ..application.use_cases import (
    DeleteDocumentUseCase,
    IngestDocumentUseCase,
    ListDocumentsUseCase,
    QueryDocumentsUseCase,
)
from ..config.settings import Settings, get_settings
from ..infrastructure.container import Container


async def get_container(request: Request) -> Container:
    """Get the DI container from app state."""
    return request.app.state.container


def get_settings_dep() -> Settings:
    """Get settings."""
    return get_settings()


async def get_ingest_use_case(
    container: Container = Depends(get_container),
) -> IngestDocumentUseCase:
    """Get document ingestion use case."""
    return IngestDocumentUseCase(
        document_repository=container.document_repository,
        vector_store=container.vector_store,
        embedding_service=container.embedding_service,
        parser_factory=container.parser_factory,
        settings=container.settings,
    )


async def get_list_documents_use_case(
    container: Container = Depends(get_container),
) -> ListDocumentsUseCase:
    """Get document listing use case."""
    return ListDocumentsUseCase(
        document_repository=container.document_repository,
    )


async def get_delete_document_use_case(
    container: Container = Depends(get_container),
) -> DeleteDocumentUseCase:
    """Get document deletion use case."""
    return DeleteDocumentUseCase(
        document_repository=container.document_repository,
        vector_store=container.vector_store,
    )


async def get_query_use_case(
    container: Container = Depends(get_container),
) -> QueryDocumentsUseCase:
    """Get query documents use case."""
    rag_agent = create_rag_agent(
        llm_service=container.llm_service,
        embedding_service=container.embedding_service,
        vector_store=container.vector_store,
        settings=container.settings,
    )
    return QueryDocumentsUseCase(rag_agent=rag_agent)
