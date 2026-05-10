"""用户API路由"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.error import app_exception_handler
from infrastructure.database.session import get_session
from services.user_service.service import UserService

router = APIRouter(prefix="/api/v1/users", tags=["用户服务"])


@router.post("/register")
async def register(nickname: str, phone: str, password: str, session: AsyncSession = Depends(get_session)):
    service = UserService(session)
    return {"code": 0, "message": "success", "data": await service.register(nickname, phone, password)}


@router.post("/login")
async def login(phone: str, password: str, session: AsyncSession = Depends(get_session)):
    service = UserService(session)
    return {"code": 0, "message": "success", "data": await service.login(phone, password)}


@router.get("/me/{user_id}")
async def get_user(user_id: UUID, session: AsyncSession = Depends(get_session)):
    service = UserService(session)
    user = await service.get_by_id(user_id)
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": str(user.id),
            "nickname": user.nickname,
            "role": user.role,
            "bio": user.bio,
            "expertise_tags": user.expertise_tags,
            "verified_status": user.verified_status,
        },
    }