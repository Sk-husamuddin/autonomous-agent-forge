import os
import sys
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["TAVILY_API_KEY"] = "test_tavily_key"
os.environ["OPENROUTER_API_KEY"] = "test_openrouter_token"
os.environ["MONGODB_URI"] = "mongodb://localhost:27017"
os.environ["MONGODB_DB"] = "test_db"


@pytest.fixture
def mock_tavily_results():
    return [
        {
            "title": "Test Competitor Analysis",
            "url": "https://example.com/competitor",
            "content": "Competitor A charges $29/month. Competitor B charges $49/month.",
            "score": 0.9
        },
        {
            "title": "Market Size Report 2024",
            "url": "https://example.com/market",
            "content": "TAM: $10B, SAM: $2B, SOM: $500M",
            "score": 0.85
        },
        {
            "title": "Customer Reviews for SaaS",
            "url": "https://example.com/reviews",
            "content": "Great product! 5 stars. Easy to use. Some bugs but overall positive.",
            "score": 0.8
        }
    ]


@pytest.fixture
def mock_github_models_response():
    def _make_response(content: str):
        mock = AsyncMock()
        mock.choices = [MagicMock()]
        mock.choices[0].message.content = content
        return mock
    return _make_response


@pytest.fixture
def sample_state():
    return {
        "startup_idea": "AI-powered project management tool for remote teams",
        "search_queries": [],
        "search_results": [],
        "competitor_data": {},
        "review_summaries": {},
        "chart_data": {},
        "report_draft": "",
        "job_status": "pending",
        "job_id": "test-job-123",
        "thread_id": "test-thread-123",
        "current_node": "starting",
        "error": ""
    }


@pytest.fixture
def empty_state():
    return {
        "startup_idea": "Completely made up product name xyz123abc that returns no results",
        "search_queries": [],
        "search_results": [],
        "competitor_data": {},
        "review_summaries": {},
        "chart_data": {},
        "report_draft": "",
        "job_status": "pending",
        "job_id": "test-job-empty",
        "thread_id": "test-thread-empty",
        "current_node": "starting",
        "error": ""
    }