"""数字分身API路由"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.session import get_session
from services.avatar_service.service import AvatarService

router = APIRouter(prefix="/api/v1/avatars", tags=["数字分身"])


@router.post("")
async def create_avatar(owner_id: UUID, name: str, description: str | None = None, session: AsyncSession = Depends(get_session)):
    service = AvatarService(session)
    avatar = await service.create(owner_id, name, description)
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": str(avatar.id),
            "name": avatar.name,
            "description": avatar.description,
            "status": avatar.status,
            "created_at": avatar.created_at.isoformat(),
        },
    }


@router.get("/{avatar_id}")
async def get_avatar(avatar_id: UUID, session: AsyncSession = Depends(get_session)):
    service = AvatarService(session)
    avatar = await service.get_by_id(avatar_id)
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": str(avatar.id),
            "owner_id": str(avatar.owner_id),
            "name": avatar.name,
            "description": avatar.description,
            "status": avatar.status,
            "greeting": avatar.greeting,
            "pricing_config": avatar.pricing_config,
            "knowledge_stats": avatar.knowledge_stats,
            "stats": avatar.stats,
            "created_at": avatar.created_at.isoformat(),
        },
    }


@router.get("")
async def list_avatars(owner_id: UUID, session: AsyncSession = Depends(get_session)):
    service = AvatarService(session)
    avatars = await service.list_by_owner(owner_id)
    return {
        "code": 0,
        "message": "success",
        "data": [
            {
                "id": str(a.id),
                "name": a.name,
                "description": a.description,
                "status": a.status,
                "stats": a.stats,
                "created_at": a.created_at.isoformat(),
            }
            for a in avatars
        ],
    }


@router.post("/{avatar_id}/activate")
async def activate_avatar(avatar_id: UUID, session: AsyncSession = Depends(get_session)):
    service = AvatarService(session)
    avatar = await service.activate(avatar_id)
    return {"code": 0, "message": "success", "data": {"id": str(avatar.id), "status": avatar.status}}


@router.post("/{avatar_id}/pause")
async def pause_avatar(avatar_id: UUID, session: AsyncSession = Depends(get_session)):
    service = AvatarService(session)
    avatar = await service.pause(avatar_id)
    return {"code": 0, "message": "success", "data": {"id": str(avatar.id), "status": avatar.status}}