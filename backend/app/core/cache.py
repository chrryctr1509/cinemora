"""Cache layer: Redis when reachable, a local SQLite file otherwise.

Redis being down must never fail a request, so every Redis error degrades to the
local fallback and Redis is skipped for a short back-off window.
"""
import json
import logging
import sqlite3
import time
from pathlib import Path
from typing import Any

import redis.asyncio as aioredis
from redis.exceptions import RedisError

from app.core.config import get_settings

logger = logging.getLogger("cinemora")

_BACKOFF_SECONDS = 30


class Cache:
    def __init__(self, url: str, path: str | Path | None = None):
        self._redis = aioredis.Redis.from_url(
            url, socket_connect_timeout=0.5, socket_timeout=0.5, decode_responses=True
        )
        # On disk so restarts do not spend the API quota again; in memory without a path.
        if path:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(
            str(path) if path else ":memory:", check_same_thread=False, isolation_level=None
        )
        self._db.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, expires REAL, raw TEXT)")
        self._db.execute("DELETE FROM cache WHERE expires <= ?", (time.time(),))
        self._down_until = 0.0

    def _redis_usable(self) -> bool:
        return time.monotonic() >= self._down_until

    def _mark_down(self, exc: Exception) -> None:
        self._down_until = time.monotonic() + _BACKOFF_SECONDS
        logger.warning("Redis unavailable, using local cache (%s)", type(exc).__name__)

    async def get(self, key: str) -> Any | None:
        if self._redis_usable():
            try:
                raw = await self._redis.get(key)
                return json.loads(raw) if raw is not None else None
            except RedisError as exc:
                self._mark_down(exc)
        row = self._db.execute(
            "SELECT raw FROM cache WHERE key = ? AND expires > ?", (key, time.time())
        ).fetchone()
        return json.loads(row[0]) if row else None

    async def set(self, key: str, value: Any, ttl: int) -> None:
        raw = json.dumps(value)
        if self._redis_usable():
            try:
                await self._redis.set(key, raw, ex=ttl)
                return
            except RedisError as exc:
                self._mark_down(exc)
        self._db.execute(
            "INSERT OR REPLACE INTO cache VALUES (?, ?, ?)", (key, time.time() + ttl, raw)
        )

    async def ping(self) -> bool:
        try:
            return bool(await self._redis.ping())
        except RedisError:
            return False


_cache: Cache | None = None


def get_cache() -> Cache:
    global _cache
    if _cache is None:
        s = get_settings()
        _cache = Cache(s.redis_url, s.cache_path)
    return _cache
