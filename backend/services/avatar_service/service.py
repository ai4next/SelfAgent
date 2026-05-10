"""数字分身服务"""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.error import NotFoundError
from infrastructure.database.models import Avatar


class AvatarService:
    """数字分身服务"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, owner_id: uuid.UUID, name: str, description: str | None = None) -> Avatar:
        """创建数字分身"""
        avatar = Avatar(
            owner_id=owner_id,
            name=name,
            description=description,
            status="building",
            pricing_config={
                "qa_price": 0,
                "subscription_monthly": 0,
                "subscription_yearly": 0,
                "consultation_price": 0,
                "free_daily_quota": 3,
            },
            knowledge_stats={"total_chunks": 0, "total_tokens": 0, "content_sources": [], "last_updated": None},
            stats={"total_conversations": 0, "total_qa_sold": 0, "total_subscribers": 0, "avg_rating": 0},
        )
        self.session.add(avatar)
        await self.session.flush()
        return avatar

    async def get_by_id(self, avatar_id: uuid.UUID) -> Avatar:
        """获取分身详情"""
        result = await self.session.execute(select(Avatar).where(Avatar.id == avatar_id))
        avatar = result.scalar_one_or_none()
        if not avatar:
            raise NotFoundError("数字分身不存在")
        return avatar

    async def update_config(self, avatar_id: uuid.UUID, **kwargs) -> Avatar:
        """更新分身配置"""
        avatar = await self.get_by_id(avatar_id)
        for key, value in kwargs.items():
            if hasattr(avatar, key):
                setattr(avatar, key, value)
        await self.session.flush()
        return avatar

    async def list_by_owner(self, owner_id: uuid.UUID) -> list[Avatar]:
        """获取IP主的所有分身"""
        result = await self.session.execute(
            select(Avatar).where(Avatar.owner_id == owner_id).order_by(Avatar.created_at.desc())
        )
        return list(result.scalars().all())

    async def activate(self, avatar_id: uuid.UUID) -> Avatar:
        """激活分身"""
        avatar = await self.get_by_id(avatar_id)
        avatar.status = "active"
        await self.session.flush()
        return avatar

    async def pause(self, avatar_id: uuid.UUID) -> Avatar:
        """暂停分身"""
        avatar = await self.get_by_id(avatar_id)
        avatar.status = "paused"
        await self.session.flush()
        return avatar