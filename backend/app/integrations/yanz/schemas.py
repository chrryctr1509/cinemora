from typing import Literal

from pydantic import BaseModel, Field


class FilmSummary(BaseModel):
    id: int
    type: Literal["movie", "tv"]
    title: str
    year: int | None = None
    poster_path: str | None = None


class FilmDetail(FilmSummary):
    overview: str | None = None
    rating: float | None = None
    runtime: int | None = None  # minutes
    genres: list[str] = Field(default_factory=list)
    total_seasons: int | None = None


class Episode(BaseModel):
    episode: int
    title: str | None = None


class Season(BaseModel):
    season: int
    episodes: list[Episode] = Field(default_factory=list)
