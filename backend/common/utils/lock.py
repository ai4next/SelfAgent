"""分布式锁 (Redis实现)"""
from __future__ import annotations

import uuid

from infrastructure.cache.redis import redis_client

LOCK_PREFIX = "lock:"
LOCK_DEFAULT_TTL = 10  # 默认10秒


class DistributedLock:
    """分布式锁（基于Redis SET NX EX）"""

    def __init__(self, key: str, ttl: int = LOCK_DEFAULT_TTL):
        self.key = f"{LOCK_PREFIX}{key}"
        self.ttl = ttl
        self._token = str(uuid.uuid4())
        self._acquired = False

    async def __aenter__(self):
        self._acquired = await redis_client.set(self.key, self._token, nx=True, ex=self.ttl)
        return self._acquired

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._acquired:
            # Lua脚本确保只有持有锁的进程才能释放
            release_script = """
            if redis.call("get", KEYS[1]) == ARGV[1] then
                return redis.call("del", KEYS[1])
            else
                return 0
            end
            """
            await redis_client.eval(release_script, 1, self.key, self._token)


async def acquire_lock(key: str, ttl: int = LOCK_DEFAULT_TTL) -> bool:
    """尝试获取锁"""
    token = str(uuid.uuid4())
    acquired = await redis_client.set(f"{LOCK_PREFIX}{key}", token, nx=True, ex=ttl)
    return bool(acquired)


async def release_lock(key: str) -> None:
    """释放锁"""
    await redis_client.delete(f"{LOCK_PREFIX}{key}")