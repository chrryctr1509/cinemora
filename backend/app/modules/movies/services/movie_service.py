from typing import Any

from app.integrations.tmdb.schemas import (
    Credits,
    MovieDetail,
    MovieSummary,
    MultiResult,
    Videos,
    WatchProviders,
    WatchProvidersRaw,
    WatchRegion,
)
from app.integrations.tmdb.service import TMDBService

KEY_CREW_JOBS = {"Director", "Writer", "Screenplay", "Producer", "Original Music Composer"}
MAX_CAST = 24


class MovieService:
    def __init__(self, tmdb: TMDBService):
        self._tmdb = tmdb

    async def list_movies(self, category: str, page: int):
        return await self._tmdb.get_page(f"/movie/{category}", MovieSummary, {"page": page})

    async def trending(self, window: str, page: int):
        return await self._tmdb.get_page(f"/trending/movie/{window}", MovieSummary, {"page": page})

    async def search(self, query: str, page: int, year: int | None):
        return await self._tmdb.get_page(
            "/search/movie", MovieSummary, {"query": query, "page": page, "year": year}
        )

    async def search_multi(self, query: str, page: int):
        items, meta = await self._tmdb.get_page(
            "/search/multi", MultiResult, {"query": query, "page": page}
        )
        return items, meta

    async def discover(self, params: dict[str, Any]):
        return await self._tmdb.get_page("/discover/movie", MovieSummary, params)

    async def detail(self, movie_id: int) -> MovieDetail:
        return await self._tmdb.get(f"/movie/{movie_id}", MovieDetail)

    async def credits(self, movie_id: int) -> Credits:
        credits = await self._tmdb.get(f"/movie/{movie_id}/credits", Credits)
        credits.cast = sorted(credits.cast, key=lambda c: c.order)[:MAX_CAST]
        credits.crew = [c for c in credits.crew if c.job in KEY_CREW_JOBS]
        return credits

    async def videos(self, movie_id: int) -> Videos:
        videos = await self._tmdb.get(f"/movie/{movie_id}/videos", Videos)
        # Only YouTube embeds are supported; trailers first, official first.
        yt = [v for v in videos.results if v.site == "YouTube"]
        yt.sort(key=lambda v: (v.type != "Trailer", not v.official))
        videos.results = yt
        return videos

    async def recommendations(self, movie_id: int, page: int):
        return await self._tmdb.get_page(
            f"/movie/{movie_id}/recommendations", MovieSummary, {"page": page}
        )

    async def similar(self, movie_id: int, page: int):
        return await self._tmdb.get_page(f"/movie/{movie_id}/similar", MovieSummary, {"page": page})

    async def watch_providers(self, movie_id: int, region: str) -> WatchProviders:
        """Where a movie can legally be watched in one region (JustWatch data via TMDB)."""
        raw = await self._tmdb.get(f"/movie/{movie_id}/watch/providers", WatchProvidersRaw)
        data = raw.results.get(region, WatchRegion())
        by_priority = lambda ps: sorted(ps, key=lambda p: p.display_priority)  # noqa: E731
        return WatchProviders(
            region=region,
            available_regions=sorted(code for code, r in raw.results.items() if r.flatrate or r.free or r.ads or r.rent or r.buy),
            link=data.link,
            flatrate=by_priority(data.flatrate),
            free=by_priority(data.free),
            ads=by_priority(data.ads),
            rent=by_priority(data.rent),
            buy=by_priority(data.buy),
        )
