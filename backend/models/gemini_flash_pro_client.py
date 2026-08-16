from models.gemini import GeminiFlashClient
from models.factory import gemini_flash_client

# Alias for legacy compatibility
GeminiFlashProClient = GeminiFlashClient
gemini_flash_pro_client = gemini_flash_client

__all__ = ["GeminiFlashProClient", "gemini_flash_pro_client"]