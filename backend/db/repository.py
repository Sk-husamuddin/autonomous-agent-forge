from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from pymongo.collection import Collection
from db.connection import DatabaseConnection


class JobRepository(ABC):
    """Abstract repository for research jobs CRUD."""

    @abstractmethod
    def create_job(self, job_id: str, thread_id: str, startup_idea: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def update_job_status(
        self, job_id: str, status: str, current_node: str = "", error: Optional[str] = None
    ) -> None:
        pass

    @abstractmethod
    def complete_job(
        self, job_id: str, report_download_url: str, chart_data: Dict[str, Any]
    ) -> None:
        pass

    @abstractmethod
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        pass


class MongoJobRepository(JobRepository):
    """MongoDB implementation of JobRepository."""

    def __init__(self, collection: Optional[Collection] = None):
        self._collection = collection

    @property
    def collection(self) -> Collection:
        if self._collection is None:
            db = DatabaseConnection.get_db()
            self._collection = db["research_jobs"]
        return self._collection

    def create_job(self, job_id: str, thread_id: str, startup_idea: str) -> Dict[str, Any]:
        now = datetime.now(timezone.utc)
        job_doc = {
            "_id": job_id,
            "thread_id": thread_id,
            "startup_idea": startup_idea,
            "status": "pending",
            "current_node": "starting",
            "created_at": now,
            "updated_at": now,
            "report_download_url": None,
            "report_pdf_path": None,
            "chart_data": None,
            "error": None,
        }
        self.collection.insert_one(job_doc)
        return job_doc

    def update_job_status(
        self, job_id: str, status: str, current_node: str = "", error: Optional[str] = None
    ) -> None:
        update = {
            "status": status,
            "updated_at": datetime.now(timezone.utc),
        }
        if current_node:
            update["current_node"] = current_node
        if error:
            update["error"] = error
        self.collection.update_one({"_id": job_id}, {"$set": update})

    def complete_job(
        self, job_id: str, report_download_url: str, chart_data: Dict[str, Any]
    ) -> None:
        self.collection.update_one(
            {"_id": job_id},
            {
                "$set": {
                    "status": "completed",
                    "report_download_url": report_download_url,
                    "report_pdf_path": report_download_url,
                    "chart_data": chart_data,
                    "updated_at": datetime.now(timezone.utc),
                    "current_node": "completed",
                }
            },
        )

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        return self.collection.find_one({"_id": job_id})
