from typing import Dict, Type
from models.base import BaseLLMClient
from models.openrouter import OpenRouterClient
from models.github_models import GitHubModelsClient
from models.gemini import GeminiFlashClient
from models.minimax import MiniMaxClient


class LLMClientFactory:
    """Factory to produce provider-specific BaseLLMClient instances."""

    _registry: Dict[str, Type[BaseLLMClient]] = {
        "openrouter": OpenRouterClient,
        "github": GitHubModelsClient,
        "gemini": GeminiFlashClient,
        "minimax": MiniMaxClient,
    }

    _instances: Dict[str, BaseLLMClient] = {}

    @classmethod
    def get_client(cls, provider: str = "openrouter", **kwargs) -> BaseLLMClient:
        provider_key = provider.lower()
        if provider_key not in cls._registry:
            raise ValueError(f"Unknown LLM provider '{provider}'. Available: {list(cls._registry.keys())}")
        
        if provider_key not in cls._instances:
            client_cls = cls._registry[provider_key]
            cls._instances[provider_key] = client_cls(**kwargs)
            
        return cls._instances[provider_key]


# Pre-instantiated singletons for easy import
openrouter_client = LLMClientFactory.get_client("openrouter")
github_models_client = LLMClientFactory.get_client("github")
gemini_flash_client = LLMClientFactory.get_client("gemini")
minimax_client = LLMClientFactory.get_client("minimax")
