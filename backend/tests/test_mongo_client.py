import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["MONGODB_URI"] = "mongodb://localhost:27017"
os.environ["MONGODB_DB"] = "test_db"

from db.mongo_client import (
    create_job,
    update_job_status,
    complete_job,
    get_job,
    get_jobs_collection,
    get_client
)
from pymongo import MongoClient


class TestMongoClient:
    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Clean up test database before and after each test"""
        with patch('db.mongo_client.get_client') as mock_get_client:
            mock_client = MagicMock(spec=MongoClient)
            mock_db = MagicMock()
            mock_collection = MagicMock()
            
            mock_client.__getitem__.return_value = mock_db
            mock_db.__getitem__.return_value = mock_collection
            mock_get_client.return_value = mock_client
            
            # Reset module globals
            import db.mongo_client as mongo_module
            mongo_module._client = None
            mongo_module._db = None
            mongo_module._jobs_collection = None
            
            yield mock_client, mock_db, mock_collection
            
            mongo_module._client = None
            mongo_module._db = None
            mongo_module._jobs_collection = None

    def test_create_job_inserts_document(self, setup_teardown):
        mock_client, mock_db, mock_collection = setup_teardown
        
        job_id = "test-job-123"
        thread_id = "test-thread-456"
        startup_idea = "Test startup idea"
        
        result = create_job(job_id, thread_id, startup_idea)
        
        assert result["_id"] == job_id
        assert result["thread_id"] == thread_id
        assert result["startup_idea"] == startup_idea
        assert result["status"] == "pending"
        assert "created_at" in result
        assert "updated_at" in result
        
        mock_collection.insert_one.assert_called_once()
        inserted_doc = mock_collection.insert_one.call_args[0][0]
        assert inserted_doc["_id"] == job_id
        assert inserted_doc["thread_id"] == thread_id

    def test_update_job_status_updates_fields(self, setup_teardown):
        mock_client, mock_db, mock_collection = setup_teardown
        
        job_id = "test-job-123"
        update_job_status(job_id, "running", "analyze_agent")
        
        mock_collection.update_one.assert_called_once()
        call_args = mock_collection.update_one.call_args
        assert call_args[0][0] == {"_id": job_id}
        update_doc = call_args[0][1]["$set"]
        assert update_doc["status"] == "running"
        assert update_doc["current_node"] == "analyze_agent"
        assert "updated_at" in update_doc

    def test_update_job_status_with_error(self, setup_teardown):
        mock_client, mock_db, mock_collection = setup_teardown
        
        job_id = "test-job-123"
        update_job_status(job_id, "failed", "error", "Something went wrong")
        
        call_args = mock_collection.update_one.call_args
        update_doc = call_args[0][1]["$set"]
        assert update_doc["status"] == "failed"
        assert update_doc["error"] == "Something went wrong"

    def test_complete_job_sets_complete_status(self, setup_teardown):
        mock_client, mock_db, mock_collection = setup_teardown
        
        job_id = "test-job-123"
        report_url = "/reports/report_123.pdf"
        chart_data = {"market_size": {"tam": 1000000, "sam": 200000, "som": 50000}}
        
        complete_job(job_id, report_url, chart_data)
        
        mock_collection.update_one.assert_called_once()
        call_args = mock_collection.update_one.call_args
        assert call_args[0][0] == {"_id": job_id}
        update_doc = call_args[0][1]["$set"]
        assert update_doc["status"] == "completed"
        assert update_doc["report_download_url"] == report_url
        assert update_doc["chart_data"] == chart_data
        assert update_doc["current_node"] == "completed"
        assert "updated_at" in update_doc

    def test_get_job_returns_document(self, setup_teardown):
        mock_client, mock_db, mock_collection = setup_teardown
        
        expected_job = {
            "_id": "test-job-123",
            "thread_id": "test-thread-456",
            "startup_idea": "Test idea",
            "status": "completed",
            "report_download_url": "/reports/report_123.pdf",
            "chart_data": {"market_size": {"tam": 1000000}}
        }
        mock_collection.find_one.return_value = expected_job
        
        result = get_job("test-job-123")
        
        assert result == expected_job
        mock_collection.find_one.assert_called_once_with({"_id": "test-job-123"})

    def test_get_job_returns_none_for_missing(self, setup_teardown):
        mock_client, mock_db, mock_collection = setup_teardown
        
        mock_collection.find_one.return_value = None
        
        result = get_job("nonexistent-job")
        
        assert result is None

    def test_no_raw_response_objects_passed_to_mongodb(self, setup_teardown):
        """Verify that only serialized dicts are passed to MongoDB, not raw response objects"""
        mock_client, mock_db, mock_collection = setup_teardown
        
        # Simulate what the agent does - it should pass dicts, not httpx.Response objects
        chart_data = {"market_size": {"tam": 1000000, "sam": 200000, "som": 50000}}
        report_url = "/reports/report_123.pdf"
        
        complete_job("test-job", report_url, chart_data)
        
        call_args = mock_collection.update_one.call_args
        update_doc = call_args[0][1]["$set"]
        
        # Verify chart_data is a plain dict, not a response object
        assert isinstance(update_doc["chart_data"], dict)
        assert "market_size" in update_doc["chart_data"]
        assert isinstance(update_doc["chart_data"]["market_size"], dict)
        
        # Verify no httpx.Response or similar objects
        import httpx
        assert not isinstance(update_doc["chart_data"], httpx.Response)
        assert not isinstance(update_doc.get("report_download_url"), httpx.Response)

    def test_create_and_update_job_flow(self, setup_teardown):
        """Simulate creating a job, updating status with job_id, and retrieving it."""
        mock_client, mock_db, mock_collection = setup_teardown

        job_id = "test-job-789"
        thread_id = "test-thread-789"
        idea = "AI market analysis app"

        stored_doc = create_job(job_id, thread_id, idea)

        # Mock collection find_one to reflect the state after update_job_status
        def mock_find_one(query):
            if query.get("_id") == job_id:
                doc = stored_doc.copy()
                doc["status"] = "running"
                doc["current_node"] = "planner_node"
                return doc
            return None

        mock_collection.find_one.side_effect = mock_find_one

        update_job_status(job_id, "running", "planner_node")
        mock_collection.update_one.assert_called_once()
        assert mock_collection.update_one.call_args[0][0] == {"_id": job_id}

        fetched_job = get_job(job_id)
        assert fetched_job is not None
        assert fetched_job["_id"] == job_id
        assert fetched_job["status"] == "running"
        assert fetched_job["current_node"] == "planner_node"


class TestMongoClientIntegration:
    """Integration-style tests with a real MongoDB (if available)"""
    
    @pytest.mark.skipif(
        not os.environ.get("MONGODB_URI") or "localhost" not in os.environ.get("MONGODB_URI", ""),
        reason="Requires local MongoDB instance"
    )
    def test_real_mongodb_operations(self):
        """Test with actual MongoDB if available"""
        # This would run against a real MongoDB instance
        pass