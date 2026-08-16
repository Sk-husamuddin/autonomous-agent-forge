from models.openrouter import OpenRouterClient
from models.factory import openrouter_client

# Alias for legacy compatibility
NemotronClient = OpenRouterClient
nemotron_client = openrouter_client

__all__ = ["NemotronClient", "nemotron_client"]