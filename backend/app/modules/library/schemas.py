import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.integrations.tmdb.schemas import MovieSummary

CATALOG_PATH = Path(__file__).parent / "catalog.json"
_ID = r"^[A-Za-z0-9_\-.]+$"  # source ids go into embed URLs, so keep them strictly URL-safe


class Source(BaseModel):
    provider: Literal["youtube", "archive"]
    id: str = Field(pattern=_ID, max_length=100)


class License(BaseModel):
    name: str
    url: str = Field(pattern=r"^https://")


class CatalogEntry(BaseModel):
    """A title that is legal to stream: Creative Commons or public domain, via its official host."""

    model_config = ConfigDict(extra="forbid")

    slug: str = Field(pattern=r"^[a-z0-9\-]+$")
    tmdb_id: int
    title: str
    source: Source
    license: License
    credit: str

    @computed_field  # type: ignore[prop-decorator]
    @property
    def embed_url(self) -> str:
        if self.source.provider == "youtube":
            return f"https://www.youtube-nocookie.com/embed/{self.source.id}?rel=0"
        return f"https://archive.org/embed/{self.source.id}"


class LibraryItem(CatalogEntry):
    movie: MovieSummary | None = None  # TMDB metadata; None if TMDB is unavailable


def load_catalog(path: Path = CATALOG_PATH) -> list[CatalogEntry]:
    entries = [CatalogEntry.model_validate(e) for e in json.loads(path.read_text(encoding="utf-8"))]
    slugs = [e.slug for e in entries]
    ids = [e.tmdb_id for e in entries]
    if len(set(slugs)) != len(slugs) or len(set(ids)) != len(ids):
        raise ValueError("Duplicate slug or tmdb_id in library catalog")
    return entries
