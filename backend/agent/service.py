import logging
from typing import Dict, Any
from agent.state import AgentState
from agent.workflow import app_graph
from db.repository import MongoJobRepository

logger = logging.getLogger(__name__)


class ResearchAgentService:
    """Service to orchestrate background research job execution."""

    def __init__(self, repository: MongoJobRepository = None):
        self.repository = repository or MongoJobRepository()

    async def run_job(self, job_id: str, thread_id: str, idea: str) -> None:
        """Run the LangGraph research graph as an asynchronous background task."""
        try:
            initial_state: AgentState = {
                "startup_idea": idea,
                "search_queries": [],
                "search_results": [],
                "competitor_data": {},
                "review_summaries": {},
                "chart_data": {},
                "report_draft": "",
                "job_status": "pending",
                "job_id": job_id,
                "thread_id": thread_id,
                "current_node": "starting",
                "error": "",
            }

            config = {"configurable": {"thread_id": thread_id}}
            await app_graph.ainvoke(initial_state, config=config)

        except Exception as e:
            error_msg = str(e)
            logger.exception(f"Job {job_id} failed with exception: {error_msg}")
            self.repository.update_job_status(job_id, "failed", "error", error_msg)
