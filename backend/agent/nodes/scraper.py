import logging
from typing import Dict, Any
from agent.state import AgentState
from tools.tavily_search import tavily_search
from db.mongo_client import update_job_status

logger = logging.getLogger(__name__)


async def scrape_agent(state: AgentState) -> Dict[str, Any]:
    """Execute Tavily searches for all queries."""
    job_id = state["job_id"]
    queries = state.get("search_queries", [])

    update_job_status(job_id, "running", "scrape_agent")

    if not queries:
        idea = state["startup_idea"]
        queries = [
            f"{idea} market size TAM SAM SOM",
            f"{idea} competitors pricing",
            f"{idea} customer reviews sentiment",
            f"{idea} industry trends 2024 2025",
            f"{idea} target audience demographics",
            f"{idea} pricing models",
            f"{idea} go-to-market strategy",
        ]

    all_results = []
    for query in queries:
        try:
            results = await tavily_search.search(query, max_results=5)
            all_results.extend(results)
        except Exception as e:
            logger.warning(f"Search failed for '{query}': {e}")

    return {
        "search_results": all_results,
        "current_node": "scrape_agent",
    }
