import os
import logging
import httpx
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_fixed

logger = logging.getLogger(__name__)


class TavilySearch:
    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY")
        self.base_url = "https://api.tavily.com"
        self.timeout = 30.0

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
    async def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        api_key = self.api_key or os.getenv("TAVILY_API_KEY")
        if not api_key:
            if os.getenv("MOCK_LLM", "false").lower() == "true":
                return [
                    {
                        "title": f"Market Analysis: {query}",
                        "url": "https://example.com/reports/market-analysis",
                        "content": f"Global market report for {query}. TAM is estimated at $4.5B with 14.2% CAGR. SAM is $1.2B, SOM is $250M. Competitors include AuditFlow ($99/mo) and ContractPulse ($49/mo)."
                    }
                ]
            raise ValueError("TAVILY_API_KEY not set")

        payload = {
            "api_key": api_key,
            "query": query,
            "search_depth": "advanced",
            "include_answer": True,
            "include_raw_content": True,
            "max_results": max_results,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/search",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])

    async def search_multiple(self, queries: List[str], max_results: int = 5) -> List[Dict[str, Any]]:
        all_results = []
        for query in queries:
            results = await self.search(query, max_results)
            all_results.extend(results)
        return all_results


tavily_search = TavilySearch()