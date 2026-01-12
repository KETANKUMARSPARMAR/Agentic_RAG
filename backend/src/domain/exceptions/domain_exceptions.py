class DomainException(Exception):
    """Base exception for all domain errors."""

    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


class DocumentNotFoundException(DomainException):
    """Raised when document is not found."""

    def __init__(self, document_id: str):
        super().__init__(
            f"Document with id '{document_id}' not found",
            "DOCUMENT_NOT_FOUND",
        )
        self.document_id = document_id


class DocumentProcessingException(DomainException):
    """Raised when document processing fails."""

    def __init__(self, document_id: str, reason: str):
        super().__init__(
            f"Failed to process document '{document_id}': {reason}",
            "DOCUMENT_PROCESSING_ERROR",
        )
        self.document_id = document_id
        self.reason = reason


class UnsupportedFileTypeException(DomainException):
    """Raised when file type is not supported."""

    def __init__(self, file_type: str, supported_types: list[str]):
        super().__init__(
            f"File type '{file_type}' is not supported. Supported types: {', '.join(supported_types)}",
            "UNSUPPORTED_FILE_TYPE",
        )
        self.file_type = file_type
        self.supported_types = supported_types


class VectorStoreException(DomainException):
    """Raised when vector store operations fail."""

    def __init__(self, operation: str, reason: str):
        super().__init__(
            f"Vector store {operation} failed: {reason}",
            "VECTOR_STORE_ERROR",
        )
        self.operation = operation
        self.reason = reason


class EmbeddingServiceException(DomainException):
    """Raised when embedding generation fails."""

    def __init__(self, reason: str):
        super().__init__(
            f"Embedding generation failed: {reason}",
            "EMBEDDING_ERROR",
        )
        self.reason = reason


class LLMServiceException(DomainException):
    """Raised when LLM operations fail."""

    def __init__(self, reason: str):
        super().__init__(
            f"LLM service error: {reason}",
            "LLM_ERROR",
        )
        self.reason = reason


class QueryProcessingException(DomainException):
    """Raised when query processing fails."""

    def __init__(self, reason: str):
        super().__init__(
            f"Query processing failed: {reason}",
            "QUERY_PROCESSING_ERROR",
        )
        self.reason = reason
