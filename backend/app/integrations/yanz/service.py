import asyncio
import json
import logging
import re
import time
from collections import defaultdict
from typing import Any, Literal

from app.core.cache import Cache
from app.core.exceptions import AppError, NotFoundError, YanzError
from app.integrations.yanz import anime
from app.integrations.yanz.client import YanzClient
from app.integrations.yanz.schemas import (
    AnimeDetail,
    AnimeSection,
    AnimeSummary,
    Episode,
    FilmDetail,
    FilmSummary,
    Season,
)

logger = logging.getLogger("cinemora")

Kind = Literal["movie", "tv"]
# Servers whose player starts by itself with "autoplay=true" (tried in Chrome; VidSrc ignores it).
_AUTOPLAY_SERVERS = {"vidy", "vidlink"}
_IFRAME_SRC = re.compile(r'(<iframe\b[^>]*?\ssrc=")([^"]+)(")', re.I)


def _with_autoplay(html: str) -> str:
    def add(match: re.Match[str]) -> str:
        url = match[2]
        return f"{match[1]}{url}{'&amp;' if '?' in url else '?'}autoplay=true{match[3]}"

    return _IFRAME_SRC.sub(add, html, count=1)


_YANZ_TYPE = {"movie": "movie", "tv": "series"}
_POSTER = re.compile(r"^https://image\.tmdb\.org/t/p/\w+(/[^/?#]+)$")
# Expired entries are kept this long so they can stand in when the quota runs out.
_KEEP_SECONDS = 30 * 86400
# Titles whose recommendations make up one extra list page (one API request each).
_SEEDS_PER_PAGE = 2
MAX_LIST_PAGE = 50
# Raise a path's number when its cached shape changes, so older entries are not served.
# /anime/detail 2: episodes carry the slug the player needs.
_CACHE_VERSION = {"/anime/detail": 2}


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
        version = f":v{_CACHE_VERSION[path]}" if path in _CACHE_VERSION else ""
        key = f"yanz:{path}{version}:{json.dumps(params, sort_keys=True)}"
        async with self._locks[key]:  # simultaneous identical requests cost one call
            entry = await self._cache.get(key)
            if entry and time.time() - entry["at"] < self._ttl:
                return entry["data"]
            try:
                raw = await self._client.get(path, params)
                try:
                    data = convert(raw)
                except (KeyError, TypeError, ValueError) as exc:
                    raise YanzError("Unexpected response from the film data service") from exc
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

    async def expand(
        self, kind: Kind, base: list[FilmSummary], page: int
    ) -> tuple[list[FilmSummary], dict[str, Any]]:
        """Page through more titles than the 20 the film API offers per list.

        The API has no paging for its lists, so page 1 is the list itself and every later
        page holds the unseen recommendations of the next titles found so far.
        """
        pool, seen, fresh = list(base), {f.id for f in base}, list(base)

        async def related(film: FilmSummary) -> list[FilmSummary]:
            try:
                return await self.recommendations(kind, film.id)
            except NotFoundError:
                return []

        for step in range(page - 1):
            seeds = pool[step * _SEEDS_PER_PAGE : (step + 1) * _SEEDS_PER_PAGE]
            fresh = []
            for films in await asyncio.gather(*(related(s) for s in seeds)):
                for film in films:
                    if film.type == kind and film.poster_path and film.id not in seen:
                        seen.add(film.id)
                        fresh.append(film)
            pool += fresh
        has_more = page < MAX_LIST_PAGE and len(pool) > (page - 1) * _SEEDS_PER_PAGE
        return fresh, {"page": page, "has_more": has_more}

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

    async def embed(
        self,
        kind: Kind,
        film_id: int,
        season: int = 1,
        episode: int = 1,
        server: str = "vidy",
        autoplay: bool = False,
    ) -> str:
        params: dict[str, Any] = {
            "id": film_id,
            "tipe": _YANZ_TYPE[kind],
            "server": server,
        }
        if kind == "tv":
            params.update({"season": season, "episode": episode})
        html = await self._client.embed(params)
        return _with_autoplay(html) if autoplay and server in _AUTOPLAY_SERVERS else html

    async def anime_home(self) -> list[AnimeSection]:
        def convert(raw):
            return [s.model_dump() for s in anime.sections(raw)]

        return [AnimeSection(**s) for s in await self._fetch("/anime/home", {}, convert)]

    async def _anime_list(self, path: str, params: dict[str, Any]) -> tuple[list[AnimeSummary], dict[str, Any]]:
        def convert(raw):
            return {
                "items": [i.model_dump() for i in anime.summaries(raw["items"])],
                "meta": {"page": params["page"], "has_more": bool(raw["has_next"])},
            }

        data = await self._fetch(path, params, convert)
        return [AnimeSummary(**i) for i in data["items"]], data["meta"]

    async def anime_latest(self, page: int) -> tuple[list[AnimeSummary], dict[str, Any]]:
        return await self._anime_list("/anime/latest", {"page": page})

    async def anime_search(self, query: str, page: int) -> tuple[list[AnimeSummary], dict[str, Any]]:
        return await self._anime_list("/anime/search", {"q": " ".join(query.lower().split()), "page": page})

    async def anime_detail(self, slug: str) -> AnimeDetail:
        """Accepts a series slug or the slug of any of its episodes."""
        return AnimeDetail(
            **await self._fetch("/anime/detail", {"slug": slug}, lambda raw: anime.detail(raw).model_dump())
        )

    async def anime_embed(self, slug: str, server: int = 1) -> str:
        """Return the provider's HTML player for an episode slug."""
        return await self._client.anime_embed(slug, server)

    async def anime_server_count(self, slug: str) -> int:
        """Number of player servers of an episode; it differs per episode."""
        return await self._fetch("/anime/episode", {"slug": slug}, lambda raw: int(raw["player"]["total_servers"]))

    async def aclose(self) -> None:
        await self._client.aclose()
