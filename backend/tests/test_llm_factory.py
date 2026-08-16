import pytest
from models.factory import LLMClientFactory
from models.base import BaseLLMClient, clean_and_parse_json
from models.openrouter import OpenRouterClient
from models.github_models import GitHubModelsClient


def test_factory_get_client():
    client = LLMClientFactory.get_client("openrouter")
    assert isinstance(client, OpenRouterClient)
    assert isinstance(client, BaseLLMClient)

    github_client = LLMClientFactory.get_client("github")
    assert isinstance(github_client, GitHubModelsClient)
    assert isinstance(github_client, BaseLLMClient)


def test_factory_invalid_provider():
    with pytest.raises(ValueError, match="Unknown LLM provider"):
        LLMClientFactory.get_client("invalid_provider")


def test_clean_and_parse_json_markdown():
    text = "```json\n{\"key\": \"value\"}\n```"
    parsed = clean_and_parse_json(text)
    assert parsed == {"key": "value"}


def test_clean_and_parse_json_fallback():
    text = "Here is JSON: {\"a\": 1, \"b\": 2} thank you."
    parsed = clean_and_parse_json(text)
    assert parsed == {"a": 1, "b": 2}
