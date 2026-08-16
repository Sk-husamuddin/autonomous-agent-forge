import logging
from pymongo.database import Database
from db.connection import DatabaseConnection

logger = logging.getLogger(__name__)


def setup_indexes(db: Database = None) -> None:
    """Ensure indexes on jobs collection for query performance."""
    try:
        target_db = db or DatabaseConnection.get_db()
        jobs = target_db["research_jobs"]
        jobs.create_index("created_at")
        jobs.create_index("status")
        jobs.create_index("thread_id")
    except Exception as e:
        logger.warning(f"Index creation skipped (no active MongoDB connection): {e}")
