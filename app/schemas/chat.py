"""
Request/response schemas for all API endpoints.
Using Pydantic for automatic validation and OpenAPI docs generation.
"""

from datetime import datetime, timezone
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000, description="User's question or message")
    conversation_id: Optional[str] = Field(default=None, description="Existing conversation ID to continue, or omit to start a new one")

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("message cannot be blank")
        return v.strip()


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    model: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Message(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ConversationHistory(BaseModel):
    conversation_id: str
    messages: List[Message]


class HealthResponse(BaseModel):
    status: str = "ok"


class VersionResponse(BaseModel):
    app_name: str
    version: str
    environment: str


class StatusResponse(BaseModel):
    status: str
    llm_provider: str
    llm_model: str
    active_conversations: int


class MetricsResponse(BaseModel):
    total_requests: int
    total_errors: int
    active_conversations: int
    uptime_seconds: float
