import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent_core import (
    planner_node,
    scrape_agent,
    analyze_agent,
    synthesize_agent,
    report_writer_agent
)
from agent_state import AgentState


class TestPlannerNode:
    @pytest.mark.asyncio
    async def test_planner_node_returns_queries(self, sample_state, mock_github_models_response):
        expected_queries = [
            "AI project management market size TAM SAM SOM",
            "AI project management competitors pricing",
            "AI project management customer reviews"
        ]
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = json.dumps(expected_queries)
            
            result = await planner_node(sample_state)
            
            assert "search_results" in result
            assert result["current_node"] == "planner_node"
            mock_call.assert_called_once()
            call_args = mock_call.call_args
            assert call_args.kwargs.get("model") == "openai/gpt-4.1"

    @pytest.mark.asyncio
    async def test_planner_node_fallback_on_error(self, sample_state):
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.side_effect = Exception("API Error")
            
            result = await planner_node(sample_state)
            
            assert "search_results" in result
            assert result["current_node"] == "planner_node"
            assert len(result.get("search_results", [])) == 0


class TestScrapeAgent:
    @pytest.mark.asyncio
    async def test_scrape_agent_executes_searches(self, sample_state, mock_tavily_results):
        expected_queries = [
            "AI project management market size TAM SAM SOM",
            "AI project management competitors pricing"
        ]
        sample_state["search_queries"] = expected_queries
        
        with patch('agent_core.tavily_search.search', new_callable=AsyncMock) as mock_search:
            mock_search.return_value = mock_tavily_results[:2]
            
            result = await scrape_agent(sample_state)
            
            assert "search_results" in result
            assert len(result["search_results"]) > 0
            assert result["current_node"] == "scrape_agent"
            assert mock_search.call_count == len(expected_queries)

    @pytest.mark.asyncio
    async def test_scrape_agent_handles_search_failure(self, sample_state):
        expected_queries = ["query1", "query2"]
        sample_state["search_queries"] = expected_queries
        
        with patch('agent_core.tavily_search.search', new_callable=AsyncMock) as mock_search:
            mock_search.side_effect = Exception("Search failed")
            
            result = await scrape_agent(sample_state)
            
            assert "search_results" in result
            assert result["search_results"] == []

    @pytest.mark.asyncio
    async def test_scrape_agent_fallback_without_queries(self, sample_state):
        """When search_queries is empty, fallback queries should be generated"""
        sample_state["search_queries"] = []
        
        with patch('agent_core.tavily_search.search', new_callable=AsyncMock) as mock_search:
            mock_search.return_value = []
            
            result = await scrape_agent(sample_state)
            
            assert "search_results" in result
            assert result["current_node"] == "scrape_agent"
            # Should use fallback queries (7 default queries)
            assert mock_search.call_count == 7


class TestAnalyzeAgent:
    @pytest.mark.asyncio
    async def test_analyze_agent_extracts_competitor_data(self, sample_state, mock_tavily_results, mock_github_models_response):
        sample_state["search_results"] = mock_tavily_results
        
        expected_response = {
            "competitors": [
                {"name": "Competitor A", "price": 29, "positioning": "Budget", "features": "Basic PM", "source_url": "https://example.com/competitor"},
                {"name": "Competitor B", "price": 49, "positioning": "Premium", "features": "Advanced PM", "source_url": "https://example.com/competitor"}
            ],
            "market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000, "source_url": "https://example.com/market"}
        }
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = json.dumps(expected_response)
            
            result = await analyze_agent(sample_state)
            
            assert "competitor_data" in result
            assert "chart_data" in result
            assert result["current_node"] == "analyze_agent"
            assert len(result["competitor_data"]["competitors"]) == 2
            assert result["chart_data"]["market_size"]["tam"] == 10000000000
            mock_call.assert_called_once()
            call_args = mock_call.call_args
            assert call_args.kwargs.get("model") == "openai/gpt-4o-mini"

    @pytest.mark.asyncio
    async def test_analyze_agent_empty_results(self, empty_state):
        empty_state["search_results"] = []
        
        result = await analyze_agent(empty_state)
        
        assert result["competitor_data"]["competitors"] == []
        assert result["chart_data"]["market_size"]["tam"] == 0
        assert result["current_node"] == "analyze_agent"

    @pytest.mark.asyncio
    async def test_analyze_agent_handles_malformed_response(self, sample_state, mock_tavily_results):
        sample_state["search_results"] = mock_tavily_results
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = "Not valid JSON"
            
            result = await analyze_agent(sample_state)
            
            assert result["competitor_data"]["competitors"] == []
            assert result["chart_data"]["market_size"]["tam"] == 0


class TestSynthesizeAgent:
    @pytest.mark.asyncio
    async def test_synthesize_agent_extracts_sentiment(self, sample_state, mock_tavily_results, mock_github_models_response):
        sample_state["search_results"] = mock_tavily_results
        
        expected_response = {
            "sentiment_distribution": {"Positive": 60, "Neutral": 30, "Negative": 10},
            "key_themes": ["Easy to use", "Good value", "Some bugs"],
            "summary": "Generally positive sentiment"
        }
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = json.dumps(expected_response)
            
            result = await synthesize_agent(sample_state)
            
            assert "review_summaries" in result
            assert "chart_data" in result
            assert result["current_node"] == "synthesize_agent"
            assert result["review_summaries"]["sentiment_distribution"]["Positive"] == 60
            assert "sentiment_distribution" in result["chart_data"]
            mock_call.assert_called_once()
            call_args = mock_call.call_args
            assert call_args.kwargs.get("model") == "openai/gpt-4o-mini"

    @pytest.mark.asyncio
    async def test_synthesize_agent_no_review_content(self, sample_state):
        sample_state["search_results"] = [
            {"title": "Technical Documentation", "content": "API reference docs", "url": "https://example.com"}
        ]
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = json.dumps({
                "sentiment_distribution": {"Positive": 0, "Neutral": 0, "Negative": 0},
                "key_themes": ["No review data found"],
                "summary": "No reviews available"
            })
            
            result = await synthesize_agent(sample_state)
            
            assert result["review_summaries"]["sentiment_distribution"]["Positive"] == 0


class TestReportWriterAgent:
    @pytest.mark.asyncio
    async def test_report_writer_agent_generates_report(self, sample_state, mock_github_models_response):
        sample_state["competitor_data"] = {
            "competitors": [{"name": "Competitor A", "price": 29, "positioning": "Budget", "features": "Basic PM", "source_url": "https://example.com"}],
            "market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000, "source_url": "https://example.com"}
        }
        sample_state["review_summaries"] = {
            "sentiment_distribution": {"Positive": 60, "Neutral": 30, "Negative": 10},
            "key_themes": ["Easy to use"],
            "summary": "Positive"
        }
        sample_state["chart_data"] = {
            "market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000},
            "competitors": [{"name": "Competitor A", "price": 29}]
        }
        
        expected_report = "# Market Research Report\n\n## Executive Summary\nTest report"
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = expected_report
            
            with patch('agent_core.generate_all_charts') as mock_charts:
                mock_charts.return_value = {}
                
                with patch('agent_core.assemble_pdf') as mock_pdf:
                    mock_pdf.return_value = "/tmp/test_report.pdf"
                    
                    result = await report_writer_agent(sample_state)
                    
                    assert "report_draft" in result
                    assert result["current_node"] == "completed"
                    assert result["job_status"] == "completed"
                    mock_call.assert_called_once()
                    call_args = mock_call.call_args
                    assert call_args.kwargs.get("model") == "openai/gpt-4.1"

    @pytest.mark.asyncio
    async def test_report_writer_agent_fallback_on_error(self, sample_state):
        sample_state["competitor_data"] = {}
        sample_state["review_summaries"] = {}
        sample_state["chart_data"] = {}
        
        with patch('agent_core.openrouter_client.call', new_callable=AsyncMock) as mock_call:
            mock_call.side_effect = Exception("API Error")
            
            with patch('agent_core.generate_all_charts') as mock_charts:
                mock_charts.return_value = {}
                
                with patch('agent_core.assemble_pdf') as mock_pdf:
                    mock_pdf.return_value = "/tmp/test_report.pdf"
                    
                    result = await report_writer_agent(sample_state)
                    
                    assert "report_draft" in result
                    assert "Data not available" in result["report_draft"] or "error" in result["report_draft"].lower()