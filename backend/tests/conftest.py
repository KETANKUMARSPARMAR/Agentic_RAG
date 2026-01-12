import pytest
from fastapi.testclient import TestClient

from src.config.settings import Settings
from src.main import create_app


@pytest.fixture
def test_settings():
    """Create test settings."""
    return Settings(
        debug=True,
        qdrant_mode="memory",
        ollama_base_url="http://localhost:11434",
    )


@pytest.fixture
def app():
    """Create test application."""
    return create_app()


@pytest.fixture
def client(app):
    """Create test client."""
    with TestClient(app) as client:
        yield client
