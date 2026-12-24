import asyncio

from app.core.cache import Cache

DOWN = "redis://127.0.0.1:1/0"


def test_local_cache_survives_restart_and_expires(tmp_path):
    path = tmp_path / "sub" / "cache.db"

    async def run():
        first = Cache(DOWN, path)
        await first.set("a", {"x": 1}, 60)
        await first.set("old", 1, -1)
        second = Cache(DOWN, path)
        assert await second.get("a") == {"x": 1}
        assert await second.get("old") is None

    asyncio.run(run())
