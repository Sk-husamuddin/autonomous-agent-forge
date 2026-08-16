import pytest
from fastapi.testclient import TestClient
from app import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health_endpoints(client: TestClient):
    """Test health check endpoints on both root and /api/health."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

    api_response = client.get("/api/health")
    assert api_response.status_code == 200
    assert api_response.json()["status"] == "healthy"


def test_research_endpoints_mounted(client: TestClient):
    """Test starting and checking research job under /api/research and /research."""
    # Test /api/research
    response = client.post(
        "/api/research",
        json={"idea": "An AI platform for automated code optimization and review"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["status"] == "pending"

    job_id = data["job_id"]
    status_res = client.get(f"/api/research/{job_id}")
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["job_id"] == job_id

    # Test /research (backwards compatibility)
    response_legacy = client.post(
        "/research",
        json={"idea": "A second test startup idea description for market analysis"},
    )
    assert response_legacy.status_code == 200


def test_codetest_endpoints_mounted(client: TestClient):
    """Test listing runs under /api/codetest/runs and /runs."""
    response = client.get("/api/codetest/runs")
    assert response.status_code == 200
    assert "runs" in response.json()

    legacy_res = client.get("/runs")
    assert legacy_res.status_code == 200


def test_codetest_run_creation(client: TestClient, monkeypatch):
    """Test creating a swarm run under /api/codetest/run and /run."""
    monkeypatch.setenv("MOCK_LLM", "true")

    # Test /api/codetest/run
    response = client.post(
        "/api/codetest/run",
        json={
            "description": "Write a python function to check if string is palindrome",
            "language": "python",
            "max_iterations": 2,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "run_id" in data
    assert data["status"] == "running"

    run_id = data["run_id"]
    get_res = client.get(f"/api/codetest/run/{run_id}")
    assert get_res.status_code == 200
    assert get_res.json()["run_id"] == run_id

    # Test legacy /run
    response_legacy = client.post(
        "/run",
        json={
            "description": "Write a python function to calculate fibonacci",
            "language": "python",
            "max_iterations": 2,
        },
    )
    assert response_legacy.status_code == 200


def test_websocket_stream_endpoint(client: TestClient, monkeypatch):
    """Test WebSocket connection to /api/codetest/run/{run_id}/stream."""
    monkeypatch.setenv("MOCK_LLM", "true")
    res = client.post(
        "/api/codetest/run",
        json={"description": "Simple WS test", "language": "python", "max_iterations": 1},
    )
    run_id = res.json()["run_id"]

    with client.websocket_connect(f"/api/codetest/run/{run_id}/stream") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "state"
        assert msg["run_id"] == run_id
