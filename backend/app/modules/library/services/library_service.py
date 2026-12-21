import asyncio
import logging

from app.core.exceptions import AppError, NotFoundError
from app.integrations.tmdb.schemas import MovieSummary
from app.integrations.tmdb.service import TMDBService
from app.modules.library.schemas import CatalogEntry, LibraryItem

logger = logging.getLogger("cinemora")


class LibraryService:
    def __init__(self, tmdb: TMDBService, entries: list[CatalogEntry]):
        self._tmdb = tmdb
        self._entries = entries

    async def _enrich(self, entry: CatalogEntry) -> LibraryItem:
        movie: MovieSummary | None = None
        try:
            movie = await self._tmdb.get(f"/movie/{entry.tmdb_id}", MovieSummary)
        except AppError:
            # Streaming must keep working even if TMDB metadata is unavailable.
            logger.warning("TMDB metadata unavailable for library item %s", entry.slug)
        return LibraryItem(**entry.model_dump(exclude={"embed_url", "media_url", "source_url"}), movie=movie)

    async def list(self) -> list[LibraryItem]:
        return list(await asyncio.gather(*(self._enrich(e) for e in self._entries)))

    async def by_slug(self, slug: str) -> LibraryItem:
        entry = next((e for e in self._entries if e.slug == slug), None)
        if entry is None:
            raise NotFoundError("This title is not in the free library")
        return await self._enrich(entry)

    async def by_tmdb_id(self, tmdb_id: int) -> LibraryItem:
        entry = next((e for e in self._entries if e.tmdb_id == tmdb_id), None)
        if entry is None:
            raise NotFoundError("This title is not in the free library")
        return await self._enrich(entry)
