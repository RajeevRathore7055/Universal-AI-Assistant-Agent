"""
Groq provider implementation.

To swap providers in the future (Bedrock, OpenAI, Anthropic, Gemini, HF
Inference), create a new class implementing LLMProvider in this same package
and select it in llm_service.py — no other file in the app needs to change.
"""

from typing import List

from groq import Groq, GroqError

from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.services.llm.base import ChatMessage, LLMProvider, LLMProviderError

logger = get_logger(__name__)


class GroqProvider(LLMProvider):
    def __init__(self):
        settings = get_settings()
        if not settings.groq_api_key:
            raise LLMProviderError("GROQ_API_KEY is not set. Add it to your .env file.")
        self._model = settings.groq_model
        self._client = Groq(api_key=settings.groq_api_key)

    @property
    def model_name(self) -> str:
        return self._model

    def generate(self, messages: List[ChatMessage]) -> str:
        try:
            completion = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=0.7,
                max_tokens=1024,
            )
            return completion.choices[0].message.content or ""
        except GroqError as e:
            logger.error(f"Groq API error: {str(e)}")
            raise LLMProviderError(f"Groq request failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error calling Groq: {str(e)}")
            raise LLMProviderError("Unexpected error while contacting the LLM provider.") from e
