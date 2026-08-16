from models.github_models import GitHubModelsClient
from models.factory import github_models_client

# Alias for legacy compatibility in existing unit tests
OpenRouterClient = GitHubModelsClient

__all__ = ["GitHubModelsClient", "OpenRouterClient", "github_models_client"]