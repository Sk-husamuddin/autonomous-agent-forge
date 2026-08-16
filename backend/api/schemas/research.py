from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    idea: str = Field(..., min_length=10, max_length=5000, description="Startup idea description")


class ResearchResponse(BaseModel):
    job_id: str
    status: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    current_node: str = ""
    report_download_url: Optional[str] = None
    report_pdf_path: Optional[str] = None
    chart_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    service: str
