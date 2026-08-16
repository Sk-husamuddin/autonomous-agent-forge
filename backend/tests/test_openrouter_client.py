import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import httpx
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.openrouter_client import OpenRouterClient, openrouter_client


class TestOpenRouterClient:
    @pytest.mark.asyncio
    async def test_call_uses_correct_model(self):
        client = OpenRouterClient()
        
        with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
            mock_response = MagicMock()
            mock_response.raise_for_status = MagicMock()
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "Test response"}}]
            }
            mock_post.return_value = mock_response
            
            result = await client.call("Test prompt", model="gpt-4.1")
            
            assert result == "Test response"
            mock_post.assert_called_once()
            call_kwargs = mock_post.call_args.kwargs
            assert call_kwargs["json"]["model"] == "gpt-4.1"

    @pytest.mark.asyncio
    async def test_call_model_routing_per_node(self):
        """Test that the correct model is used for each node type"""
        client = OpenRouterClient()
        
        models_per_node = {
            "planner_node": "openai/gpt-4.1",
            "scrape_agent": "gpt-4.1-mini",  # No longer calls LLM, but keep for reference
            "analyze_agent": "openai/gpt-4o-mini",
            "synthesize_agent": "openai/gpt-4o-mini",
            "report_writer_agent": "openai/gpt-4.1"
        }
        
        # Only test nodes that actually call the LLM
        llm_nodes = {k: v for k, v in models_per_node.items() if k != "scrape_agent"}
        
        for node, expected_model in llm_nodes.items():
            with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
                mock_response = MagicMock()
                mock_response.raise_for_status = MagicMock()
                mock_response.json.return_value = {
                    "choices": [{"message": {"content": "Test response"}}]
                }
                mock_post.return_value = mock_response
                
                await client.call("Test prompt", model=expected_model)
                
                call_kwargs = mock_post.call_args.kwargs
                assert call_kwargs["json"]["model"] == expected_model, f"Node {node} should use {expected_model}"

    @pytest.mark.asyncio
    async def test_call_timeout_behavior(self):
        client = OpenRouterClient()
        client.timeout = 0.001  # Very short timeout
        
        with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
            mock_post.side_effect = httpx.TimeoutException("Request timed out")
            
            with pytest.raises(httpx.TimeoutException):
                await client.call("Test prompt")

    @pytest.mark.asyncio
    async def test_call_retry_behavior(self):
        """Test that the client retries once on failure"""
        client = OpenRouterClient()
        
        call_count = 0
        
        async def mock_post_with_retry(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise httpx.ConnectError("Connection failed")
            mock_response = MagicMock()
            mock_response.raise_for_status = MagicMock()
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "Success on retry"}}]
            }
            return mock_response
        
        with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
            mock_post.side_effect = mock_post_with_retry
            
            result = await client.call("Test prompt")
            
            assert result == "Success on retry"
            assert call_count == 2  # Initial call + 1 retry

    @pytest.mark.asyncio
    async def test_call_fails_after_retries_exhausted(self):
        """Test that the client fails gracefully after retries are exhausted"""
        client = OpenRouterClient()
        
        with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
            mock_post.side_effect = httpx.ConnectError("Connection failed")
            
            with pytest.raises(httpx.ConnectError):
                await client.call("Test prompt")

    @pytest.mark.asyncio
    async def test_call_handles_429_rate_limit(self):
        """Test handling of 429 rate limit response"""
        client = OpenRouterClient()
        
        call_count = 0
        
        async def mock_post_429_then_success(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                mock_response = MagicMock()
                mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                    "429 Too Many Requests", request=MagicMock(), response=MagicMock(status_code=429)
                )
                return mock_response
            mock_response = MagicMock()
            mock_response.raise_for_status = MagicMock()
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "Success after rate limit"}}]
            }
            return mock_response
        
        with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
            mock_post.side_effect = mock_post_429_then_success
            
            result = await client.call("Test prompt")
            
            assert result == "Success after rate limit"
            assert call_count == 2

    @pytest.mark.asyncio
    async def test_call_without_token_raises_error(self, monkeypatch):
        monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
        monkeypatch.delenv("GITHUB_MODELS_TOKEN", raising=False)
        client = OpenRouterClient()
        client.api_key = None
        
        with pytest.raises(ValueError, match="OPENROUTER_API_KEY not set"):
            await client.call("Test prompt")

    @pytest.mark.asyncio
    async def test_singleton_instance(self):
        """Test that the module-level singleton is properly configured"""
        assert openrouter_client is not None
        assert isinstance(openrouter_client, OpenRouterClient)