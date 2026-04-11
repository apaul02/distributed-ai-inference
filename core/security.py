import time
import redis.asyncio as redis
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/1")

redis_client = redis.from_url(REDIS_URL, decode_responses=True)

async def rate_limiter(request: Request):
    client_ip = request.client.host #pyright: ignore
    key = f"rate_limit: {client_ip}"

    request_count = await redis_client.incr(key)

    if request_count == 1:
        await redis_client.expire(key, 60)

    if request_count > 5:
        raise HTTPException(status_code=429, detail="Rate limit exceeed. Try again in a minute")


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()

        response = await call_next(request)

        process_time =  time.perf_counter() - start_time

        response.headers["X-Process-Time"] = f"{process_time:.4f} sec"

        print(f"[{request.method}] {request.url.path} - {response.status_code} - {process_time:.4f}s")

        return response

