import uuid
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from api.schemas.research import ResearchRequest, ResearchResponse, JobStatusResponse
from api.deps import get_job_repository, get_agent_service
from db.repository import JobRepository
from agent.service import ResearchAgentService

router = APIRouter(tags=["Research"])


@router.post("/research", response_model=ResearchResponse)
async def start_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
    repo: JobRepository = Depends(get_job_repository),
    service: ResearchAgentService = Depends(get_agent_service),
):
    """Start a new market research job."""
    job_id = str(uuid.uuid4())
    thread_id = str(uuid.uuid4())

    repo.create_job(job_id, thread_id, request.idea)
    background_tasks.add_task(service.run_job, job_id, thread_id, request.idea)

    return ResearchResponse(job_id=job_id, status="pending")


@router.get("/research/{job_id}", response_model=JobStatusResponse)
async def get_research_status(
    job_id: str,
    repo: JobRepository = Depends(get_job_repository),
):
    """Get the status of a research job."""
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    report_url = job.get("report_download_url") or job.get("report_pdf_path")

    return JobStatusResponse(
        job_id=job["_id"],
        status=job["status"],
        current_node=job.get("current_node", ""),
        report_download_url=report_url,
        report_pdf_path=report_url,
        chart_data=job.get("chart_data"),
        error=job.get("error"),
    )
