import os
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
from dotenv import load_dotenv

from config import get_settings

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", get_settings().MONGODB_URI)
MONGODB_DB = os.getenv("MONGODB_DB", get_settings().MONGODB_DB)

_client: Optional[MongoClient] = None
_db: Optional[Database] = None
_jobs_collection: Optional[Collection] = None


def get_client() -> MongoClient:
    global _client
    if _client is None:
        uri = os.getenv("MONGODB_URI", get_settings().MONGODB_URI)
        _client = MongoClient(uri, serverSelectionTimeoutMS=1000)
    return _client


def get_db() -> Database:
    global _db
    if _db is None:
        db_name = os.getenv("MONGODB_DB", get_settings().MONGODB_DB)
        _db = get_client()[db_name]
    return _db


def get_jobs_collection() -> Collection:
    global _jobs_collection
    if _jobs_collection is None:
        _jobs_collection = get_db()["research_jobs"]
    return _jobs_collection


def create_job(job_id: str, thread_id: str, startup_idea: str) -> Dict[str, Any]:
    jobs = get_jobs_collection()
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
    jobs.insert_one(job_doc)
    return job_doc


def update_job_status(job_id: str, status: str, current_node: str = "", error: Optional[str] = None) -> None:
    jobs = get_jobs_collection()
    update = {
        "status": status,
        "updated_at": datetime.now(timezone.utc),
    }
    if current_node:
        update["current_node"] = current_node
    if error:
        update["error"] = error
    jobs.update_one({"_id": job_id}, {"$set": update})


def complete_job(job_id: str, report_download_url: str, chart_data: Dict[str, Any]) -> None:
    jobs = get_jobs_collection()
    jobs.update_one(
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


def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    jobs = get_jobs_collection()
    return jobs.find_one({"_id": job_id})