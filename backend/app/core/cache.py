"""Cache layer: Redis when reachable, in-process TTL dict otherwise.

Redis being down must never fail a request, so every Redis error degrades to the
in-memory fallback and Redis is skipped for a short back-off window.
"""
import json
import logging
import time
from typing import Any

import redis.asyncio as aioredis
from redis.exceptions import RedisError

from app.core.config import get_settings

logger = logging.getLogger("cinemora")

_BACKOFF_SECONDS = 30


class Cache:
    def __init__(self, url: str):
        self._redis = aioredis.Redis.from_url(
            url, socket_connect_timeout=0.5, socket_timeout=0.5, decode_responses=True
        )
        self._memory: dict[str, tuple[float, str]] = {}
        self._down_until = 0.0

    def _redis_usable(self) -> bool:
        return time.monotonic() >= self._down_until

    def _mark_down(self, exc: Exception) -> None:
        self._down_until = time.monotonic() + _BACKOFF_SECONDS
        logger.warning("Redis unavailable, using in-memory cache (%s)", type(exc).__name__)

    async def get(self, key: str) -> Any | None:
        if self._redis_usable():
            try:
                raw = await self._redis.get(key)
                return json.loads(raw) if raw is not None else None
            except RedisError as exc:
                self._mark_down(exc)
        item = self._memory.get(key)
        if item and item[0] > time.monotonic():
            return json.loads(item[1])
        self._memory.pop(key, None)
        return None

    async def set(self, key: str, value: Any, ttl: int) -> None:
        raw = json.dumps(value)
        if self._redis_usable():
            try:
                await self._redis.set(key, raw, ex=ttl)
                return
            except RedisError as exc:
                self._mark_down(exc)
        self._memory[key] = (time.monotonic() + ttl, raw)

    async def ping(self) -> bool:
        try:
            return bool(await self._redis.ping())
        except RedisError:
            return False

    def clear_memory(self) -> None:
        self._memory.clear()
        self._down_until = 0.0


_cache: Cache | None = None


def get_cache() -> Cache:
    global _cache
    if _cache is None:
        _cache = Cache(get_settings().redis_url)
    return _cache
