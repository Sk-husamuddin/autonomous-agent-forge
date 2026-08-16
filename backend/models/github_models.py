import os
import logging
import httpx
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_fixed
from models.base import BaseLLMClient

logger = logging.getLogger(__name__)


class GitHubModelsClient(BaseLLMClient):
    """Client for GitHub Models API."""

    def __init__(self, api_key: Optional[str] = None, timeout: float = 30.0):
        super().__init__(timeout=timeout)
        self.api_key = api_key
        self.base_url = "https://models.inference.ai.azure.com" if os.getenv("GITHUB_MODELS_TOKEN") else "https://openrouter.ai/api/v1"

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
    async def call(self, prompt: str, model: Optional[str] = "gpt-4o", **kwargs) -> str:
        if self.api_key is not None:
            api_key = self.api_key
        else:
            api_key = os.getenv("GITHUB_MODELS_TOKEN") or os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            if os.getenv("MOCK_LLM", "false").lower() == "true":
                return self._generate_mock_response(prompt)
            raise ValueError("OPENROUTER_API_KEY not set")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model or "gpt-4o",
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

    def _generate_mock_response(self, prompt: str) -> str:
        p_lower = prompt.lower()
        if "market research planner" in p_lower:
            return '["market size TAM SAM SOM", "competitors pricing models", "customer sentiment reviews", "industry trends 2025", "target customer demographics"]'
        
        if "market research analyst" in p_lower:
            return '''{
  "competitors": [
    {"name": "AuditFlow AI", "price": 99, "positioning": "Leader in contract auditing", "features": "Contract OCR, Slack alerts", "source_url": "https://example.com/auditflow"},
    {"name": "ContractPulse", "price": 49, "positioning": "SMB billing assistant", "features": "Automated reminders", "source_url": "https://example.com/contractpulse"}
  ],
  "market_size": {
    "tam": 4500000000,
    "sam": 1200000000,
    "som": 250000000,
    "source_url": "https://example.com/market-size"
  }
}'''

        if "sentiment analysis" in p_lower:
            return '''{
  "sentiment_distribution": {
    "Positive": 68,
    "Neutral": 22,
    "Negative": 10
  },
  "key_drivers": {
    "positive": ["Reduces manual contract audit time", "Automates payment deadline reminders"],
    "negative": ["Desire for deeper accounting integrations"]
  }
}'''

        return """# Market Research & Intelligence Report

## Executive Summary
This market intelligence report provides a strategic synthesis of the market opportunity, competitive dynamics, customer sentiment, and go-to-market recommendations for your startup concept.

## Market Analysis (TAM / SAM / SOM)
- **Total Addressable Market (TAM)**: **$4.5B** global market for AI-driven contract management & automated billing workflows.
- **Serviceable Addressable Market (SAM)**: **$1.2B** targeting freelancers, boutique agencies, and SMB professional service providers.
- **Serviceable Obtainable Market (SOM)**: **$250M** realistic 3-year revenue target capturing 20% of SMB agency demand.

## Competitor Analysis
1. **AuditFlow AI** ($99/mo) — Market leader in contract OCR & payment term extraction.
2. **ContractPulse** ($49/mo) — Entry-level invoicing & basic contract audit tool.

## Customer Sentiment & Feedback Polarity
- **68% Positive**: Users praise automated payment deadline tracking and contract risk identification.
- **22% Neutral**: Feedback focuses on desire for broader accounting integrations.
- **10% Negative**: Concerns over onboarding setup for non-standard legal contracts.

## Strategic Recommendations
1. Launch with seamless integrations for Stripe, QuickBooks, and Xero.
2. Offer a tiered pricing model ($29/mo freelancer, $99/mo agency team).
3. Emphasize automated contract risk extraction in marketing campaigns.
"""
