import json
import logging
import re
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from tenacity import retry, stop_after_attempt, wait_fixed

logger = logging.getLogger(__name__)


def clean_and_parse_json(text: str, default: Any = None) -> Any:
    """Safely parse JSON from LLM text output, stripping markdown code fences."""
    if not text or not isinstance(text, str):
        return default

    cleaned = text.strip()
    if "```json" in cleaned:
        cleaned = cleaned.split("```json")[1].split("```")[0].strip()
    elif "```" in cleaned:
        cleaned = cleaned.split("```")[1].split("```")[0].strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.warning(f"JSON decoding failed: {e}. Raw text snippet: {cleaned[:200]}")
        match = re.search(r"(\[.*\]|\{.*\})", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass
        return default


class BaseLLMClient(ABC):
    """Abstract Base Class for LLM Clients following Strategy Pattern."""

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    @abstractmethod
    async def call(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
        """Execute an asynchronous call to the LLM endpoint."""
        pass

    async def call_structured(
        self, prompt: str, model: Optional[str] = None, default: Any = None, **kwargs
    ) -> Any:
        """Call LLM and automatically parse JSON output."""
        raw_response = await self.call(prompt, model=model, **kwargs)
        return clean_and_parse_json(raw_response, default=default)
