from datetime import datetime, timezone
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class JobDocument(BaseModel):
    id: str = Field(..., alias="_id")
    thread_id: str
    startup_idea: str
    status: str = "pending"
    current_node: str = "starting"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    report_download_url: Optional[str] = None
    report_pdf_path: Optional[str] = None
    chart_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

    class Config:
        populate_by_name = True
