"""
FastAPI application entrypoint.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.logging_config import get_logger, setup_logging
from app.middleware.rate_limiter import RateLimitMiddleware
from app.routers import chat

setup_logging()
logger = get_logger(__name__)
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A domain-agnostic AI assistant backed by a swappable LLM provider abstraction.",
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Rate limiting ---
app.add_middleware(RateLimitMiddleware)

# --- API routes ---
app.include_router(chat.router, tags=["assistant"])

# --- Serve the frontend (static files) ---
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
def serve_frontend():
    return FileResponse("frontend/index.html")


@app.on_event("startup")
def on_startup():
    logger.info(f"{settings.app_name} v{settings.app_version} starting in '{settings.environment}' mode")
    logger.info(f"LLM provider: {settings.llm_provider} | model: {settings.groq_model}")
