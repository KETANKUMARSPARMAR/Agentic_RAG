from abc import ABC, abstractmethod
from typing import AsyncIterator


class ILLMService(ABC):
    """Interface for LLM operations."""

    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """Generate text completion."""
        pass

    @abstractmethod
    async def generate_json(self, prompt: str) -> dict:
        """Generate structured JSON output."""
        pass

    @abstractmethod
    async def stream(self, prompt: str) -> AsyncIterator[str]:
        """Stream text completion."""
        pass
