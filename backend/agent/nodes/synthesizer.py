import logging
from typing import Dict, Any
from agent.state import AgentState
from models.factory import openrouter_client
from models.base import clean_and_parse_json
from db.mongo_client import update_job_status

logger = logging.getLogger(__name__)


async def synthesize_agent(state: AgentState) -> Dict[str, Any]:
    """Synthesize customer reviews and sentiment."""
    search_results = state["search_results"]
    job_id = state["job_id"]

    update_job_status(job_id, "running", "synthesize_agent")

    fallback_data = {
        "sentiment_distribution": {"Positive": 0, "Neutral": 0, "Negative": 0},
        "key_themes": ["No review data found"],
        "summary": "No review data available."
    }

    if not search_results:
        return {
            "review_summaries": fallback_data,
            "chart_data": {**state.get("chart_data", {}), "sentiment_distribution": fallback_data["sentiment_distribution"]},
            "current_node": "synthesize_agent",
        }

    review_content = "\n\n".join([
        f"Title: {r.get('title', '')}\nContent: {r.get('content', '')[:3000]}"
        for r in search_results[:15]
        if any(kw in r.get('title', '').lower() for kw in ['review', 'rating', 'feedback', 'customer', 'user'])
    ])

    if not review_content:
        review_content = "\n\n".join([
            f"Title: {r.get('title', '')}\nContent: {r.get('content', '')[:2000]}"
            for r in search_results[:10]
        ])

    prompt = f"""You are a customer sentiment analyst. Analyze the following content for customer reviews and sentiment.

Content:
{review_content}

Extract and return ONLY a JSON object with these fields:
{{
  "sentiment_distribution": {{
    "Positive": number,
    "Neutral": number,
    "Negative": number
  }},
  "key_themes": ["string"],
  "summary": "string"
}}

Percentages should sum to 100. If no reviews found, return zeros and note it."""

    try:
        response = await openrouter_client.call(prompt, model="openai/gpt-4o-mini", temperature=0.1)
        data = clean_and_parse_json(response, default=fallback_data)
        if not isinstance(data, dict):
            data = fallback_data
    except Exception as e:
        logger.warning(f"Synthesize agent failed: {e}")
        data = fallback_data

    return {
        "review_summaries": data,
        "chart_data": {**state.get("chart_data", {}), "sentiment_distribution": data.get("sentiment_distribution", {})},
        "current_node": "synthesize_agent",
    }
