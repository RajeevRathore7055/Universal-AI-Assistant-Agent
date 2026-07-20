"""
Centralized application configuration.
All values are read from environment variables (.env file locally,
Lambda environment variables in production). Nothing is hardcoded.
"""

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- App metadata ---
    app_name: str = "Universal AI Assistant"
    app_version: str = "1.0.0"
    environment: str = Field(default="development")  # development | production

    # --- LLM provider ---
    llm_provider: str = Field(default="groq")  # abstraction switch point
    groq_api_key: str = Field(default="")
    # gpt-oss-120b is Groq's recommended high-quality general-purpose model
    # (Llama 3.3 70B / 3.1 8B were deprecated by Groq in June 2026).
    # For lower latency / cheaper usage, swap to "openai/gpt-oss-20b".
    groq_model: str = Field(default="openai/gpt-oss-120b")

    # --- Hugging Face (embeddings / future RAG) ---
    huggingface_api_key: str = Field(default="")
    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")

    # --- CORS ---
    allowed_origins: str = Field(default="*")

    # --- Rate limiting ---
    rate_limit_per_minute: int = Field(default=30)

    # --- Logging ---
    log_level: str = Field(default="INFO")

    # --- AWS (used only when deployed, optional locally) ---
    knowledge_bucket: str = Field(default="")
    aws_region: str = Field(default="us-east-1")

    @property
    def cors_origins_list(self) -> List[str]:
        if self.allowed_origins == "*":
            return ["*"]
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — .env is read once per process."""
    return Settings()
