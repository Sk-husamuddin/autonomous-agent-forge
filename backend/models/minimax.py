import os
import httpx
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_fixed
from models.base import BaseLLMClient


class MiniMaxClient(BaseLLMClient):
    """Client for MiniMax API."""

    def __init__(self, api_key: Optional[str] = None, timeout: float = 30.0):
        super().__init__(timeout=timeout)
        self.api_key = api_key or os.getenv("MINIMAX_API_KEY")
        self.base_url = "https://api.minimax.chat/v1"

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
    async def call(self, prompt: str, model: Optional[str] = "MiniMax-M3", **kwargs) -> str:
        if not self.api_key:
            raise ValueError("MINIMAX_API_KEY not set")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model or "MiniMax-M3",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", 0.3),
            "max_tokens": kwargs.get("max_tokens", 4096),
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
