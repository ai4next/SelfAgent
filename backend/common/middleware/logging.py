"""请求日志中间件"""
from __future__ import annotations

import time
import uuid
from typing import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp


class RequestLogMiddleware(BaseHTTPMiddleware):
    """请求日志中间件：记录方法/路径/状态码/耗时"""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        request_id = str(uuid.uuid4())[:8]
        start = time.time()

        # 注入request_id
        request.scope["__request_id__"] = request_id
        request.scope["__timestamp__"] = int(start)

        response = await call_next(request)

        elapsed = time.time() - start
        # 仅记录非健康检查的请求
        if request.url.path != "/health":
            print(f"[{request_id}] {request.method} {request.url.path} → {response.status_code} ({elapsed*1000:.0f}ms)")

        response.headers["X-Request-ID"] = request_id
        return response