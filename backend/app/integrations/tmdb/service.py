import json
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from app.core.cache import Cache
from app.core.config import get_settings
from app.core.exceptions import TMDBError
from app.integrations.tmdb.client import TMDBClient

M = TypeVar("M", bound=BaseModel)

LANGUAGE = "en-US"


class TMDBService:
    """Cached, validated access to TMDB. Business modules build on this."""

    def __init__(self, client: TMDBClient, cache: Cache, ttl: int | None = None):
        self._client = client
        self._cache = cache
        self._ttl = ttl or get_settings().cache_ttl_seconds

    async def fetch(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        params = {"language": LANGUAGE, **(params or {})}
        key = f"tmdb:{path}:{json.dumps(params, sort_keys=True, default=str)}"
        cached = await self._cache.get(key)
        if cached is not None:
            return cached
        data = await self._client.get(path, params)
        await self._cache.set(key, data, self._ttl)
        return data

    async def get(self, path: str, model: type[M], params: dict[str, Any] | None = None) -> M:
        data = await self.fetch(path, params)
        try:
            return model.model_validate(data)
        except ValidationError as exc:
            raise TMDBError("Unexpected response from TMDB") from exc

    async def get_page(
        self, path: str, item: type[M], params: dict[str, Any] | None = None
    ) -> tuple[list[M], dict[str, int]]:
        """Fetch a paginated list endpoint -> (items, pagination meta)."""
        data = await self.fetch(path, params)
        try:
            items = [item.model_validate(r) for r in data.get("results", [])]
        except ValidationError as exc:
            raise TMDBError("Unexpected response from TMDB") from exc
        meta = {
            "page": data.get("page", 1),
            # TMDB serves at most 500 pages
            "total_pages": min(data.get("total_pages", 1), 500),
            "total_results": data.get("total_results", len(items)),
        }
        return items, meta
