"""用户服务"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth.jwt import create_access_token, hash_password, verify_password
from common.exceptions.error import NotFoundError, UnauthorizedError
from infrastructure.database.models import User


class UserService:
    """用户服务"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def register(self, nickname: str, phone: str, password: str) -> dict:
        """注册新用户"""
        user = User(nickname=nickname, phone=phone)
        # 实际项目中password应加密存储
        self.session.add(user)
        await self.session.flush()
        token = create_access_token({"sub": str(user.id), "role": user.role})
        return {"user_id": str(user.id), "token": token, "nickname": user.nickname}

    async def login(self, phone: str, password: str) -> dict:
        """用户登录"""
        result = await self.session.execute(select(User).where(User.phone == phone))
        user = result.scalar_one_or_none()
        if not user:
            raise UnauthorizedError("手机号未注册")
        token = create_access_token({"sub": str(user.id), "role": user.role})
        return {"user_id": str(user.id), "token": token, "nickname": user.nickname}

    async def get_by_id(self, user_id: UUID) -> User:
        """获取用户信息"""
        result = await self.session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundError("用户不存在")
        return user

    async def apply_ip_owner(self, user_id: UUID, real_name: str, bio: str, expertise_tags: list[str]) -> User:
        """申请成为IP主"""
        user = await self.get_by_id(user_id)
        user.real_name = real_name
        user.bio = bio
        user.expertise_tags = expertise_tags
        user.role = "ip_owner"
        user.verified_status = "pending"
        await self.session.flush()
        return user