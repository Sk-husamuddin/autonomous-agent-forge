import logging
from typing import Dict, Any
from agent.state import AgentState
from models.factory import openrouter_client
from models.base import clean_and_parse_json
from db.mongo_client import update_job_status

logger = logging.getLogger(__name__)


async def planner_node(state: AgentState) -> Dict[str, Any]:
    """Generate search queries for the startup idea."""
    idea = state["startup_idea"]
    job_id = state["job_id"]

    update_job_status(job_id, "running", "planner_node")

    prompt = f"""You are a market research planner. Given a startup idea, generate 5-7 specific search queries to gather comprehensive market data.

Startup Idea: {idea}

Generate search queries for:
1. Market size and growth (TAM/SAM/SOM)
2. Key competitors and their pricing
3. Customer reviews and sentiment
4. Industry trends and regulations
5. Target customer demographics
6. Pricing models in the industry
7. Go-to-market strategies

Return ONLY a JSON array of search query strings. No additional text."""

    try:
        response = await openrouter_client.call(prompt, model="openai/gpt-4.1", temperature=0.3)
        queries = clean_and_parse_json(response, default=None)
        if not isinstance(queries, list):
            queries = [q.strip() for q in response.strip().split("\n") if q.strip() and not q.startswith("```")]
    except Exception as e:
        logger.warning(f"Planner node call failed: {e}")
        queries = [
            f"{idea} market size TAM SAM SOM",
            f"{idea} competitors pricing",
            f"{idea} customer reviews sentiment",
            f"{idea} industry trends 2024 2025",
            f"{idea} target audience demographics",
            f"{idea} pricing models",
            f"{idea} go-to-market strategy",
        ]

    return {
        "search_queries": queries,
        "search_results": [],
        "current_node": "planner_node",
    }
