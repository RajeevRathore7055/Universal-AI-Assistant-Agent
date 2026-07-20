"""
Abstract LLM provider interface.

Every concrete provider (Groq, Bedrock, OpenAI, Anthropic, HF Inference, Gemini...)
implements this interface. The rest of the app (routers, LLMService facade) only
ever talks to this interface — never to a specific provider's SDK directly.
This is what makes swapping providers a one-file change.
"""

from abc import ABC, abstractmethod
from typing import List, TypedDict


class ChatMessage(TypedDict):
    role: str  # "system" | "user" | "assistant"
    content: str


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, messages: List[ChatMessage]) -> str:
        """
        Send a list of chat messages to the LLM and return the assistant's
        text response. Must raise LLMProviderError on failure.
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def model_name(self) -> str:
        raise NotImplementedError


class LLMProviderError(Exception):
    """Raised when an LLM provider call fails (network, auth, rate limit, etc.)."""
    pass
