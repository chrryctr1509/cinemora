"""Typed shapes of the TMDB payloads we expose. Unknown fields are dropped."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Genre(_Model):
    id: int
    name: str


class MovieSummary(_Model):
    id: int
    title: str
    overview: str | None = None
    poster_path: str | None = None
    backdrop_path: str | None = None
    release_date: str | None = None
    vote_average: float = 0
    vote_count: int = 0
    popularity: float = 0
    genre_ids: list[int] = Field(default_factory=list)


class TVSummary(_Model):
    id: int
    name: str
    overview: str | None = None
    poster_path: str | None = None
    backdrop_path: str | None = None
    first_air_date: str | None = None
    vote_average: float = 0
    vote_count: int = 0
    popularity: float = 0
    genre_ids: list[int] = Field(default_factory=list)


class MultiResult(_Model):
    id: int
    media_type: Literal["movie", "tv", "person"]
    title: str | None = None
    name: str | None = None
    overview: str | None = None
    poster_path: str | None = None
    profile_path: str | None = None
    backdrop_path: str | None = None
    release_date: str | None = None
    first_air_date: str | None = None
    vote_average: float = 0


class CastMember(_Model):
    id: int
    name: str
    character: str | None = None
    profile_path: str | None = None
    order: int = 999


class CrewMember(_Model):
    id: int
    name: str
    job: str | None = None
    department: str | None = None
    profile_path: str | None = None


class Credits(_Model):
    id: int
    cast: list[CastMember] = Field(default_factory=list)
    crew: list[CrewMember] = Field(default_factory=list)


class Video(_Model):
    id: str
    key: str
    name: str
    site: str
    type: str
    official: bool = False


class Videos(_Model):
    id: int
    results: list[Video] = Field(default_factory=list)


class ProductionCompany(_Model):
    id: int
    name: str
    logo_path: str | None = None
    origin_country: str | None = None


class MovieDetail(MovieSummary):
    tagline: str | None = None
    runtime: int | None = None
    status: str | None = None
    genres: list[Genre] = Field(default_factory=list)
    production_companies: list[ProductionCompany] = Field(default_factory=list)


class TVDetail(TVSummary):
    tagline: str | None = None
    status: str | None = None
    number_of_seasons: int | None = None
    number_of_episodes: int | None = None
    genres: list[Genre] = Field(default_factory=list)


class PersonDetail(_Model):
    id: int
    name: str
    biography: str | None = None
    birthday: str | None = None
    place_of_birth: str | None = None
    profile_path: str | None = None
    known_for_department: str | None = None


class PersonCredit(_Model):
    id: int
    media_type: Literal["movie", "tv"]
    title: str | None = None
    name: str | None = None
    character: str | None = None
    job: str | None = None
    poster_path: str | None = None
    release_date: str | None = None
    first_air_date: str | None = None
    vote_average: float = 0


class PersonCredits(_Model):
    id: int
    cast: list[PersonCredit] = Field(default_factory=list)
    crew: list[PersonCredit] = Field(default_factory=list)


class WatchProvider(_Model):
    provider_id: int
    provider_name: str
    logo_path: str | None = None
    display_priority: int = 0


class WatchRegion(_Model):
    link: str | None = None
    flatrate: list[WatchProvider] = Field(default_factory=list)
    free: list[WatchProvider] = Field(default_factory=list)
    ads: list[WatchProvider] = Field(default_factory=list)
    rent: list[WatchProvider] = Field(default_factory=list)
    buy: list[WatchProvider] = Field(default_factory=list)


class WatchProvidersRaw(_Model):
    id: int
    results: dict[str, WatchRegion] = Field(default_factory=dict)


class WatchProviders(WatchRegion):
    """Availability for one region. Data is provided by JustWatch via TMDB."""

    region: str
    available_regions: list[str] = Field(default_factory=list)
