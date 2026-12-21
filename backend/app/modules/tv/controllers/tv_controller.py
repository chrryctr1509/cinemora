from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_tmdb_service
from app.integrations.tmdb.schemas import Credits, TVDetail, TVSummary, Videos
from app.integrations.tmdb.service import TMDBService
from app.utils.responses import success_body

router = APIRouter(prefix="/tv", tags=["tv"])
Page = Annotated[int, Query(ge=1, le=500)]
Tmdb = Annotated[TMDBService, Depends(get_tmdb_service)]


@router.get("/popular")
async def popular(tmdb: Tmdb, page: Page = 1):
    items, meta = await tmdb.get_page("/tv/popular", TVSummary, {"page": page})
    return success_body("Popular TV series retrieved successfully", items, meta)


@router.get("/top-rated")
async def top_rated(tmdb: Tmdb, page: Page = 1):
    items, meta = await tmdb.get_page("/tv/top_rated", TVSummary, {"page": page})
    return success_body("Top rated TV series retrieved successfully", items, meta)


@router.get("/{series_id}")
async def detail(series_id: int, tmdb: Tmdb):
    return success_body("TV series retrieved successfully", await tmdb.get(f"/tv/{series_id}", TVDetail))


@router.get("/{series_id}/credits")
async def credits(series_id: int, tmdb: Tmdb):
    return success_body("Credits retrieved successfully", await tmdb.get(f"/tv/{series_id}/credits", Credits))


@router.get("/{series_id}/videos")
async def videos(series_id: int, tmdb: Tmdb):
    data = await tmdb.get(f"/tv/{series_id}/videos", Videos)
    data.results = [v for v in data.results if v.site == "YouTube"]
    return success_body("Videos retrieved successfully", data)
