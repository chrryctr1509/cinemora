from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_tmdb_service
from app.integrations.tmdb.service import TMDBService
from app.modules.movies.services.movie_service import MovieService
from app.utils.responses import success_body

router = APIRouter(prefix="/movies", tags=["movies"])

Page = Annotated[int, Query(ge=1, le=500)]
Q = Annotated[str, Query(min_length=1, max_length=200)]
SortBy = Literal[
    "popularity.desc", "popularity.asc", "vote_average.desc", "vote_average.asc",
    "primary_release_date.desc", "primary_release_date.asc", "revenue.desc",
]


def get_service(tmdb: TMDBService = Depends(get_tmdb_service)) -> MovieService:
    return MovieService(tmdb)


Svc = Annotated[MovieService, Depends(get_service)]


def _list(message: str, result):
    items, meta = result
    return success_body(message, items, meta)


# NOTE: fixed paths are declared before "/{movie_id}" so they are not shadowed.
@router.get("/popular")
async def popular(svc: Svc, page: Page = 1):
    return _list("Popular movies retrieved successfully", await svc.list_movies("popular", page))


@router.get("/top-rated")
async def top_rated(svc: Svc, page: Page = 1):
    return _list("Top rated movies retrieved successfully", await svc.list_movies("top_rated", page))


@router.get("/upcoming")
async def upcoming(svc: Svc, page: Page = 1):
    return _list("Upcoming movies retrieved successfully", await svc.list_movies("upcoming", page))


@router.get("/now-playing")
async def now_playing(svc: Svc, page: Page = 1):
    return _list("Now playing movies retrieved successfully", await svc.list_movies("now_playing", page))


@router.get("/trending")
async def trending(svc: Svc, window: Literal["day", "week"] = "day", page: Page = 1):
    return _list("Trending movies retrieved successfully", await svc.trending(window, page))


@router.get("/search")
async def search(
    svc: Svc, q: Q, page: Page = 1, year: Annotated[int | None, Query(ge=1870, le=2100)] = None
):
    return _list("Search results retrieved successfully", await svc.search(q, page, year))


@router.get("/search-multi")
async def search_multi(svc: Svc, q: Q, page: Page = 1):
    return _list("Search results retrieved successfully", await svc.search_multi(q, page))


@router.get("/discover")
async def discover(
    svc: Svc,
    page: Page = 1,
    genre: Annotated[str | None, Query(pattern=r"^\d+(,\d+)*$", max_length=100)] = None,
    year: Annotated[int | None, Query(ge=1870, le=2100)] = None,
    min_rating: Annotated[float | None, Query(ge=0, le=10)] = None,
    sort_by: SortBy = "popularity.desc",
):
    params = {
        "page": page,
        "with_genres": genre,
        "primary_release_year": year,
        "vote_average.gte": min_rating,
        "vote_count.gte": 50 if min_rating is not None or sort_by.startswith("vote_average") else None,
        "sort_by": sort_by,
    }
    return _list("Movies retrieved successfully", await svc.discover(params))


@router.get("/{movie_id}")
async def detail(movie_id: int, svc: Svc):
    return success_body("Movie retrieved successfully", await svc.detail(movie_id))


@router.get("/{movie_id}/credits")
async def credits(movie_id: int, svc: Svc):
    return success_body("Credits retrieved successfully", await svc.credits(movie_id))


@router.get("/{movie_id}/videos")
async def videos(movie_id: int, svc: Svc):
    return success_body("Videos retrieved successfully", await svc.videos(movie_id))


@router.get("/{movie_id}/watch-providers")
async def watch_providers(
    movie_id: int,
    svc: Svc,
    region: Annotated[str, Query(pattern=r"^[A-Za-z]{2}$")] = "ID",
):
    data = await svc.watch_providers(movie_id, region.upper())
    return success_body("Watch providers retrieved successfully", data)


@router.get("/{movie_id}/recommendations")
async def recommendations(movie_id: int, svc: Svc, page: Page = 1):
    return _list("Recommendations retrieved successfully", await svc.recommendations(movie_id, page))


@router.get("/{movie_id}/similar")
async def similar(movie_id: int, svc: Svc, page: Page = 1):
    return _list("Similar movies retrieved successfully", await svc.similar(movie_id, page))
