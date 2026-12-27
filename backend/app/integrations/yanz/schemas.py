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


class AnimeSummary(BaseModel):
    slug: str
    title: str
    poster_url: str | None = None
    format: str | None = None  # TV, Movie, ONA, Special
    label: str | None = None  # latest episode, or the airing status in search results


class AnimeSection(BaseModel):
    name: str
    items: list[AnimeSummary] = Field(default_factory=list)


class AnimeEpisode(BaseModel):
    episode: str
    slug: str | None = None
    released: str | None = None


class AnimeDetail(BaseModel):
    slug: str
    title: str
    alternative_titles: str | None = None
    poster_url: str | None = None
    overview: str | None = None
    rating: float | None = None
    status: str | None = None
    format: str | None = None
    studio: str | None = None
    season: str | None = None
    duration: str | None = None
    total_episodes: int | None = None
    genres: list[str] = Field(default_factory=list)
    episodes: list[AnimeEpisode] = Field(default_factory=list)
