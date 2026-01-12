import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from src.api.middleware.error_handler import ErrorHandlerMiddleware
from src.api.routes import chat_router, documents_router, health_router
from src.config.settings import get_settings
from src.infrastructure.container import Container

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    settings = get_settings()
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")

    # Initialize container
    container = await Container.create(settings)
    app.state.container = container

    logger.info("Application startup complete")

    yield

    # Cleanup
    logger.info("Application shutdown")
    Container.reset()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Document Ingestion and Agentic RAG Q&A System",
        lifespan=lifespan,
    )

    # Add middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],#settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(ErrorHandlerMiddleware)

    # Register routes
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(documents_router, prefix="/api/v1")
    app.include_router(chat_router, prefix="/api/v1")

    @app.get("/")
    async def root():
        """Root endpoint."""
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
        }

    return app


# Create app instance for uvicorn
app = create_app()

# uvicorn src.main:app --reload --port 8000

def main():
    uvicorn.run(
        "src.main:app",  # module:app
        host="0.0.0.0",
        port=8000,
        reload=True      # dev only
    )

if __name__ == "__main__":
    main()