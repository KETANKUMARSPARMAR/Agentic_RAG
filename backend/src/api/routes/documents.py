import logging
import os
from pathlib import Path

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status

from ..dependencies import (
    get_delete_document_use_case,
    get_ingest_use_case,
    get_list_documents_use_case,
    get_settings_dep,
)
from ..schemas.document_schemas import (
    DocumentListResponse,
    DocumentResponse,
    DocumentUploadResponse,
)
from ...application.use_cases import (
    DeleteDocumentUseCase,
    IngestDocumentUseCase,
    ListDocumentsUseCase,
)
from ...config.settings import Settings
from ...domain.exceptions import UnsupportedFileTypeException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    ingest_use_case: IngestDocumentUseCase = Depends(get_ingest_use_case),
    settings: Settings = Depends(get_settings_dep),
):
    """Upload and ingest a document."""
    # Validate file
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided",
        )

    # Check file extension
    extension = Path(file.filename).suffix.lower().lstrip(".")
    if extension not in settings.supported_file_types:
        raise UnsupportedFileTypeException(extension, settings.supported_file_types)

    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset

    max_size = settings.max_file_size_mb * 1024 * 1024
    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.max_file_size_mb}MB",
        )

    # Save file temporarily
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    import uuid
    temp_filename = f"{uuid.uuid4()}_{file.filename}"
    temp_path = upload_dir / temp_filename

    try:
        async with aiofiles.open(temp_path, "wb") as f:
            content = await file.read()
            await f.write(content)

        logger.info(f"Saved uploaded file: {temp_path}")

        # Process document
        result = await ingest_use_case.execute(
            file_path=str(temp_path),
            filename=file.filename,
        )

        return DocumentResponse(**result.to_dict())

    except Exception as e:
        # Clean up on error
        if temp_path.exists():
            os.remove(temp_path)
        raise


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    list_use_case: ListDocumentsUseCase = Depends(get_list_documents_use_case),
):
    """List all documents."""
    result = await list_use_case.execute(page=page, limit=limit)
    return DocumentListResponse(**result.to_dict())


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    list_use_case: ListDocumentsUseCase = Depends(get_list_documents_use_case),
):
    """Get a specific document."""
    from ...domain.exceptions import DocumentNotFoundException

    doc = await list_use_case._document_repository.get_by_id(document_id)
    if doc is None:
        raise DocumentNotFoundException(document_id)

    from ..schemas.document_schemas import DocumentResponse
    from ...application.dto.document_dto import DocumentDTO

    return DocumentResponse(**DocumentDTO.from_entity(doc).to_dict())


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: str,
    delete_use_case: DeleteDocumentUseCase = Depends(get_delete_document_use_case),
):
    """Delete a document."""
    await delete_use_case.execute(document_id)
