"""
Simple in-memory sliding-window rate limiter.

Note: this is per-process memory. On Lambda, each warm container tracks its
own counts independently — fine for a learning/demo project. For real
multi-instance production rate limiting, back this with Redis/DynamoDB instead.
"""

import time
from collections import defaultdict, deque

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.settings = get_settings()
        self.requests: dict[str, deque] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        # Don't rate-limit health/status checks
        if request.url.path in ("/health", "/status"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        window = 60  # seconds
        limit = self.settings.rate_limit_per_minute

        bucket = self.requests[client_ip]
        while bucket and now - bucket[0] > window:
            bucket.popleft()

        if len(bucket) >= limit:
            logger.warning(f"Rate limit exceeded for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={"error": "Rate limit exceeded. Please slow down and try again shortly."},
            )

        bucket.append(now)
        return await call_next(request)
