"""
LLM Service — the single facade the rest of the app depends on.

This is the ONE file that needs a small edit to switch LLM providers.
Example: to add Bedrock, write app/services/llm/bedrock_provider.py
implementing LLMProvider, then add an "elif provider == 'bedrock':" branch
below. Nothing in routers/ or schemas/ changes.
"""

from functools import lru_cache

from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.services.llm.base import ChatMessage, LLMProvider, LLMProviderError
from app.services.llm.groq_provider import GroqProvider
from app.utils.prompt_templates import SYSTEM_PROMPT

logger = get_logger(__name__)


def _build_provider() -> LLMProvider:
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "groq":
        return GroqProvider()

    # ---- Future providers plug in here, e.g.: ----
    # if provider == "bedrock":
    #     from app.services.llm.bedrock_provider import BedrockProvider
    #     return BedrockProvider()
    # if provider == "openai":
    #     from app.services.llm.openai_provider import OpenAIProvider
    #     return OpenAIProvider()

    raise LLMProviderError(f"Unknown LLM provider configured: '{provider}'")


@lru_cache
def get_llm_provider() -> LLMProvider:
    return _build_provider()


class LLMService:
    """Wraps a provider with conversation-formatting logic used by routers."""

    def __init__(self):
        self.provider = get_llm_provider()

    def ask(self, user_message: str, history: list) -> str:
        messages: list[ChatMessage] = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": user_message})

        return self.provider.generate(messages)

    @property
    def model_name(self) -> str:
        return self.provider.model_name
