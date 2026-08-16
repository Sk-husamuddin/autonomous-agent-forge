import os
import httpx
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_fixed
from models.base import BaseLLMClient


class GeminiFlashClient(BaseLLMClient):
    """Client for Google Gemini Flash API."""

    def __init__(self, api_key: Optional[str] = None, timeout: float = 30.0):
        super().__init__(timeout=timeout)
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.default_model = "gemini-2.5-flash-lite"

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
    async def call(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")

        target_model = model or self.default_model
        headers = {
            "Content-Type": "application/json",
        }

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": kwargs.get("temperature", 0.2),
                "maxOutputTokens": kwargs.get("max_tokens", 8192),
            },
        }

        url = f"{self.base_url}/models/{target_model}:generateContent?key={self.api_key}"

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
