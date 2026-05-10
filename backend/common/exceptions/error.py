"""统一异常处理"""
from __future__ import annotations

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class AppException(HTTPException):
    """业务异常基类"""

    def __init__(self, code: int, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        super().__init__(status_code=status_code, detail=message)


class NotFoundError(AppException):
    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=404, message=message, status_code=404)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "未认证"):
        super().__init__(code=401, message=message, status_code=401)


class ForbiddenError(AppException):
    def __init__(self, message: str = "无权限"):
        super().__init__(code=403, message=message, status_code=403)


class QuotaExceededError(AppException):
    def __init__(self, message: str = "今日免费额度已用完"):
        super().__init__(code=3003, message=message, status_code=402)


class InsufficientBalanceError(AppException):
    def __init__(self, message: str = "余额不足"):
        super().__init__(code=3001, message=message, status_code=402)


async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message,
            "data": None,
            "request_id": request.headers.get("x-request-id", ""),
            "timestamp": int(request.scope.get("__timestamp__", 0)),
        },
    )