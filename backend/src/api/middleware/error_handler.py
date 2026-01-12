import logging
import traceback

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from ...domain.exceptions.domain_exceptions import (
    DocumentNotFoundException,
    DocumentProcessingException,
    DomainException,
    UnsupportedFileTypeException,
)

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Global error handling middleware."""

    EXCEPTION_STATUS_MAP = {
        DocumentNotFoundException: status.HTTP_404_NOT_FOUND,
        UnsupportedFileTypeException: status.HTTP_400_BAD_REQUEST,
        DocumentProcessingException: status.HTTP_422_UNPROCESSABLE_ENTITY,
    }

    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response

        except DomainException as e:
            status_code = self.EXCEPTION_STATUS_MAP.get(
                type(e), status.HTTP_500_INTERNAL_SERVER_ERROR
            )

            logger.warning(
                f"Domain exception: {e.code} - {e.message}",
                extra={"request_path": request.url.path},
            )

            return JSONResponse(
                status_code=status_code,
                content={
                    "error": {
                        "code": e.code,
                        "message": e.message,
                    }
                },
            )

        except Exception as e:
            logger.error(
                f"Unhandled exception: {str(e)}\n{traceback.format_exc()}",
                extra={"request_path": request.url.path},
            )

            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": {
                        "code": "INTERNAL_ERROR",
                        "message": "An unexpected error occurred",
                    }
                },
            )
