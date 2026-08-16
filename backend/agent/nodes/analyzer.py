import logging
from typing import Dict, Any
from agent.state import AgentState
from models.factory import openrouter_client
from models.base import clean_and_parse_json
from db.mongo_client import update_job_status

logger = logging.getLogger(__name__)


async def analyze_agent(state: AgentState) -> Dict[str, Any]:
    """Analyze search results for competitor data, market size, etc."""
    search_results = state["search_results"]
    job_id = state["job_id"]

    update_job_status(job_id, "running", "analyze_agent")

    fallback_data = {
        "competitors": [],
        "market_size": {"tam": 0, "sam": 0, "som": 0}
    }

    if not search_results:
        return {
            "competitor_data": fallback_data,
            "chart_data": fallback_data,
            "current_node": "analyze_agent",
        }

    context = "\n\n".join([
        f"Title: {r.get('title', '')}\nURL: {r.get('url', '')}\nContent: {r.get('content', '')[:2000]}"
        for r in search_results[:20]
    ])

    prompt = f"""You are a market research analyst. Analyze the following search results and extract structured data.

Search Results:
{context}

Extract and return ONLY a JSON object with these fields:
{{
  "competitors": [
    {{
      "name": "string",
      "price": number,
      "positioning": "string",
      "features": "string",
      "source_url": "string"
    }}
  ],
  "market_size": {{
    "tam": number,
    "sam": number,
    "som": number,
    "source_url": "string"
  }}
}}

If data is not found, use 0 for numbers and empty arrays. Do not hallucinate data."""

    try:
        response = await openrouter_client.call(prompt, model="openai/gpt-4o-mini", temperature=0.1)
        data = clean_and_parse_json(response, default=fallback_data)
        if not isinstance(data, dict):
            data = fallback_data
    except Exception as e:
        logger.warning(f"Analyze agent failed: {e}")
        data = fallback_data

    chart_data = {
        "market_size": data.get("market_size", {"tam": 0, "sam": 0, "som": 0}),
        "competitors": data.get("competitors", []),
    }

    return {
        "competitor_data": data,
        "chart_data": chart_data,
        "current_node": "analyze_agent",
    }
