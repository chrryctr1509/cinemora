from app.core.exceptions import NotFoundError
from app.modules.library.schemas import CatalogEntry


class LibraryService:
    """The free library is fully local, so it works without any film API."""

    def __init__(self, entries: list[CatalogEntry]):
        self._entries = entries

    def list(self) -> list[CatalogEntry]:
        return self._entries

    def by_slug(self, slug: str) -> CatalogEntry:
        return self._find("slug", slug)

    def by_film_id(self, film_id: int) -> CatalogEntry:
        return self._find("film_id", film_id)

    def _find(self, field: str, value: str | int) -> CatalogEntry:
        entry = next((e for e in self._entries if getattr(e, field) == value), None)
        if entry is None:
            raise NotFoundError("This title is not in the free library")
        return entry
