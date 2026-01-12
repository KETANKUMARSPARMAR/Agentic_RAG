import logging

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ...domain.exceptions import EmbeddingServiceException
from ...domain.interfaces.embedding_service import IEmbeddingService

logger = logging.getLogger(__name__)

# Model embedding dimensions
EMBEDDING_DIMENSIONS = {
    "nomic-embed-text": 768,
    "mxbai-embed-large": 1024,
    "all-minilm": 384,
}


class OllamaEmbeddingService(IEmbeddingService):
    """Ollama implementation of embedding service."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "nomic-embed-text",
        timeout: int = 120,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout
        self._dimension = EMBEDDING_DIMENSIONS.get(model, 768)

    @property
    def embedding_dimension(self) -> int:
        """Return the dimension of embeddings."""
        return self._dimension

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def embed_query(self, text: str) -> list[float]:
        """Generate embedding for a query."""
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/api/embeddings",
                    json={
                        "model": self._model,
                        "prompt": text,
                    },
                )
                response.raise_for_status()
                data = response.json()
                return data["embedding"]

        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama API error: {e.response.status_code}")
            raise EmbeddingServiceException(f"HTTP {e.response.status_code}: {e.response.text}")
        except httpx.RequestError as e:
            logger.error(f"Ollama connection error: {e}")
            raise EmbeddingServiceException(f"Connection error: {str(e)}")
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise EmbeddingServiceException(str(e))

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple documents."""
        embeddings = []
        for text in texts:
            embedding = await self.embed_query(text)
            embeddings.append(embedding)
        return embeddings
