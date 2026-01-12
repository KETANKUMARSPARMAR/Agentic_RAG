import json
import logging
import re
from typing import AsyncIterator

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ...domain.exceptions import LLMServiceException
from ...domain.interfaces.llm_service import ILLMService

logger = logging.getLogger(__name__)


class OllamaLLMService(ILLMService):
    """Ollama implementation of LLM service."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llama3.2",
        timeout: int = 120,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def generate(self, prompt: str) -> str:
        """Generate text completion."""
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/api/generate",
                    json={
                        "model": self._model,
                        "prompt": prompt,
                        "stream": False,
                    },
                )
                response.raise_for_status()
                data = response.json()
                return data["response"]

        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama API error: {e.response.status_code}")
            raise LLMServiceException(f"HTTP {e.response.status_code}: {e.response.text}")
        except httpx.RequestError as e:
            logger.error(f"Ollama connection error: {e}")
            raise LLMServiceException(f"Connection error: {str(e)}")
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise LLMServiceException(str(e))

    async def generate_json(self, prompt: str) -> dict:
        """Generate structured JSON output."""
        # Add JSON instruction to prompt
        json_prompt = f"""{prompt}

IMPORTANT: Respond ONLY with valid JSON. No additional text or explanation."""

        response = await self.generate(json_prompt)

        # Try to extract JSON from response
        try:
            # Try direct parsing first
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to find JSON in the response
            json_match = re.search(r"\{[\s\S]*\}", response)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass

            # Return a default structure if parsing fails
            logger.warning(f"Failed to parse JSON from response: {response[:200]}")
            return {"error": "Failed to parse JSON", "raw_response": response}

    async def stream(self, prompt: str) -> AsyncIterator[str]:
        """Stream text completion."""
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self._base_url}/api/generate",
                    json={
                        "model": self._model,
                        "prompt": prompt,
                        "stream": True,
                    },
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                if "response" in data:
                                    yield data["response"]
                                if data.get("done", False):
                                    break
                            except json.JSONDecodeError:
                                continue

        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama API error: {e.response.status_code}")
            raise LLMServiceException(f"HTTP {e.response.status_code}")
        except httpx.RequestError as e:
            logger.error(f"Ollama connection error: {e}")
            raise LLMServiceException(f"Connection error: {str(e)}")
        except Exception as e:
            logger.error(f"LLM streaming failed: {e}")
            raise LLMServiceException(str(e))
