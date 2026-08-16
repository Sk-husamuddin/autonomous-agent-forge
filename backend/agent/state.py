from typing import TypedDict, Annotated, List, Dict, Any
from operator import add


class AgentState(TypedDict):
    startup_idea: str
    search_queries: List[str]
    search_results: Annotated[List[Dict[str, Any]], add]
    competitor_data: Dict[str, Any]
    review_summaries: Dict[str, Any]
    chart_data: Dict[str, Any]
    report_draft: str
    job_status: str
    job_id: str
    thread_id: str
    current_node: str
    error: str
