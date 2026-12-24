from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.core.dependencies import get_yanz_service
from app.integrations.yanz.service import YanzService
from app.utils.responses import success_body

router = APIRouter(prefix="/movies", tags=["movies"])
Yanz = Annotated[YanzService, Depends(get_yanz_service)]
MovieId = Annotated[int, Path(ge=1)]


# NOTE: fixed paths are declared before "/{movie_id}" so they are not shadowed.
@router.get("/trending")
async def trending(yanz: Yanz):
    return success_body("Trending movies retrieved successfully", await yanz.trending())


@router.get("/popular")
async def popular(yanz: Yanz):
    return success_body("Popular movies retrieved successfully", await yanz.popular("movie"))


@router.get("/{movie_id}")
async def detail(movie_id: MovieId, yanz: Yanz):
    return success_body("Movie retrieved successfully", await yanz.detail("movie", movie_id))


@router.get("/{movie_id}/recommendations")
async def recommendations(movie_id: MovieId, yanz: Yanz):
    items = await yanz.recommendations("movie", movie_id)
    return success_body("Recommendations retrieved successfully", items)
