"""Redis 缓存封装"""
from __future__ import annotations

import json
from typing import Any

import redis.asyncio as aioredis

from common.config import settings

redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)


async def get(key: str) -> Any | None:
    val = await redis_client.get(key)
    if val is None:
        return None
    try:
        return json.loads(val)
    except (json.JSONDecodeError, TypeError):
        return val


async def set(key: str, value: Any, expire: int = 3600) -> None:
    val = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    await redis_client.setex(key, expire, val)


async def delete(key: str) -> None:
    await redis_client.delete(key)


async def incr(key: str, amount: int = 1) -> int:
    return await redis_client.incrby(key, amount)


async def exists(key: str) -> bool:
    return await redis_client.exists(key) > 0