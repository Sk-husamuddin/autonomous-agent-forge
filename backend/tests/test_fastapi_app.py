import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app import app
from api.deps import get_job_repository, get_agent_service


@pytest.fixture
def client():
    with patch("app.setup_indexes"):
        with TestClient(app) as test_client:
            yield test_client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "market-research-agent"


def test_start_research_endpoint(client):
    mock_repo = MagicMock()
    mock_service = MagicMock()

    app.dependency_overrides[get_job_repository] = lambda: mock_repo
    app.dependency_overrides[get_agent_service] = lambda: mock_service

    try:
        payload = {"idea": "AI-powered market research tool for startups"}
        response = client.post("/research", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "pending"
    finally:
        app.dependency_overrides.clear()


def test_get_research_status_not_found(client):
    mock_repo = MagicMock()
    mock_repo.get_job.return_value = None
    app.dependency_overrides[get_job_repository] = lambda: mock_repo

    try:
        response = client.get("/research/non-existent-job-id")
        assert response.status_code == 404
        assert response.json()["detail"] == "Job not found"
    finally:
        app.dependency_overrides.clear()


def test_get_research_status_found(client):
    mock_repo = MagicMock()
    mock_repo.get_job.return_value = {
        "_id": "job-123",
        "status": "completed",
        "current_node": "completed",
        "report_download_url": "/reports/report_123.pdf",
        "report_pdf_path": "/reports/report_123.pdf",
        "chart_data": {"market_size": {"tam": 1000}},
        "error": None,
    }
    app.dependency_overrides[get_job_repository] = lambda: mock_repo

    try:
        response = client.get("/research/job-123")
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == "job-123"
        assert data["status"] == "completed"
        assert data["report_download_url"] == "/reports/report_123.pdf"
    finally:
        app.dependency_overrides.clear()
