import asyncio
import json
import logging
import re
import time
from collections import defaultdict
from typing import Any, Literal

from app.core.cache import Cache
from app.core.exceptions import AppError, NotFoundError, YanzError
from app.integrations.yanz.client import YanzClient
from app.integrations.yanz.schemas import Episode, FilmDetail, FilmSummary, Season

logger = logging.getLogger("cinemora")

Kind = Literal["movie", "tv"]
_YANZ_TYPE = {"movie": "movie", "tv": "series"}
_POSTER = re.compile(r"^https://image\.tmdb\.org/t/p/\w+(/[^/?#]+)$")
# Expired entries are kept this long so they can stand in when the quota runs out.
_KEEP_SECONDS = 30 * 86400


def _summary(item: dict[str, Any]) -> dict[str, Any]:
    poster = _POSTER.match(item.get("poster") or "")
    return {
        "id": item["id"],
        "type": "tv" if item["type"] == "series" else "movie",
        "title": item["title"],
        "year": item.get("year") or None,
        "poster_path": poster.group(1) if poster else None,
    }


class YanzService:
    """Cached, validated access to Yanz film metadata.

    Only the fields mapped here leave this class. Yanz payloads also carry player
    links and an embed URL containing our API key; both are dropped before caching.
    """

    def __init__(self, client: YanzClient, cache: Cache, ttl: int):
        self._client = client
        self._cache = cache
        self._ttl = ttl
        self._locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def _fetch(self, path: str, params: dict[str, Any], convert) -> Any:
        key = f"yanz:{path}:{json.dumps(params, sort_keys=True)}"
        async with self._locks[key]:  # simultaneous identical requests cost one call
            entry = await self._cache.get(key)
            if entry and time.time() - entry["at"] < self._ttl:
                return entry["data"]
            try:
                raw = await self._client.get(path, params)
                try:
                    data = convert(raw)
                except (KeyError, TypeError, ValueError) as exc:
                    raise YanzError("Unexpected response from Yanz") from exc
            except NotFoundError:
                raise
            except AppError as exc:
                if entry:
                    logger.warning("Serving stale %s (%s)", path, exc.code)
                    return entry["data"]
                raise
            await self._cache.set(key, {"at": time.time(), "data": data}, _KEEP_SECONDS)
            return data

    async def _list(self, path: str, params: dict[str, Any] | None = None) -> list[FilmSummary]:
        def convert(raw):
            return [FilmSummary(**_summary(i)).model_dump() for i in raw["items"]]

        return [FilmSummary(**i) for i in await self._fetch(path, params or {}, convert)]

    async def trending(self) -> list[FilmSummary]:
        return await self._list("/film/trending")

    async def popular(self, kind: Kind) -> list[FilmSummary]:
        return await self._list("/film/populer" if kind == "movie" else "/film/series")

    async def recommendations(self, kind: Kind, film_id: int) -> list[FilmSummary]:
        params = {"id": film_id, "tipe": _YANZ_TYPE[kind]}
        return await self._list("/film/rekomendasi", params)

    async def search(self, query: str, page: int) -> tuple[list[FilmSummary], dict[str, int]]:
        def convert(raw):
            return {
                "items": [FilmSummary(**_summary(i)).model_dump() for i in raw["items"]],
                "meta": {k: int(raw[k]) for k in ("page", "total_pages", "total_results")},
            }

        params = {"q": " ".join(query.lower().split()), "page": page}
        data = await self._fetch("/film/search", params, convert)
        return [FilmSummary(**i) for i in data["items"]], data["meta"]

    async def detail(self, kind: Kind, film_id: int) -> FilmDetail:
        def convert(raw):
            minutes = re.match(r"\d+", str(raw.get("runtime") or ""))
            return FilmDetail(
                **_summary(raw),
                overview=raw.get("plot"),
                rating=raw.get("rating") or None,
                runtime=int(minutes.group()) if minutes else None,
                genres=raw.get("genres") or [],
                total_seasons=raw.get("total_seasons"),
            ).model_dump()

        params = {"id": film_id, "tipe": _YANZ_TYPE[kind]}
        return FilmDetail(**await self._fetch("/film/detail", params, convert))

    async def season(self, film_id: int, season: int) -> Season:
        def convert(raw):
            episodes = [Episode(episode=e["episode"], title=e.get("title")) for e in raw["episodes"]]
            return Season(season=raw["season"], episodes=episodes).model_dump()

        params = {"id": film_id, "season": season}
        return Season(**await self._fetch("/film/season", params, convert))

    async def aclose(self) -> None:
        await self._client.aclose()
