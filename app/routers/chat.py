"""
API routes.
"""

import time

from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.models.conversation import conversation_store
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    MetricsResponse,
    StatusResponse,
    VersionResponse,
)
from app.services.llm.base import LLMProviderError
from app.services.llm.llm_service import LLMService

logger = get_logger(__name__)
router = APIRouter()

_start_time = time.time()
_metrics = {"total_requests": 0, "total_errors": 0}


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    _metrics["total_requests"] += 1

    conversation_id = request.conversation_id
    if not conversation_id or not conversation_store.exists(conversation_id):
        conversation_id = conversation_store.create_conversation()

    history = conversation_store.get_history(conversation_id)

    try:
        llm_service = LLMService()
        answer = llm_service.ask(request.message, history)
    except LLMProviderError as e:
        _metrics["total_errors"] += 1
        logger.error(f"LLM provider error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e)) from e
    except Exception as e:
        _metrics["total_errors"] += 1
        logger.exception("Unexpected error in /chat")
        raise HTTPException(status_code=500, detail="Internal server error.") from e

    conversation_store.add_message(conversation_id, "user", request.message)
    conversation_store.add_message(conversation_id, "assistant", answer)

    return ChatResponse(
        response=answer,
        conversation_id=conversation_id,
        model=llm_service.model_name,
    )


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/version", response_model=VersionResponse)
def version() -> VersionResponse:
    settings = get_settings()
    return VersionResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )


@router.get("/status", response_model=StatusResponse)
def status() -> StatusResponse:
    settings = get_settings()
    try:
        llm_service = LLMService()
        model_name = llm_service.model_name
        llm_status = "connected"
    except LLMProviderError as e:
        model_name = "unavailable"
        llm_status = f"error: {str(e)}"

    return StatusResponse(
        status=llm_status,
        llm_provider=settings.llm_provider,
        llm_model=model_name,
        active_conversations=conversation_store.count(),
    )


@router.get("/metrics", response_model=MetricsResponse)
def metrics() -> MetricsResponse:
    return MetricsResponse(
        total_requests=_metrics["total_requests"],
        total_errors=_metrics["total_errors"],
        active_conversations=conversation_store.count(),
        uptime_seconds=round(time.time() - _start_time, 2),
    )
