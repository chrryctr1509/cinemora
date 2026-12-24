from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.core.dependencies import get_yanz_service
from app.integrations.yanz.service import YanzService
from app.utils.responses import success_body

router = APIRouter(prefix="/tv", tags=["tv"])
Yanz = Annotated[YanzService, Depends(get_yanz_service)]
SeriesId = Annotated[int, Path(ge=1)]


@router.get("/popular")
async def popular(yanz: Yanz):
    return success_body("Popular TV series retrieved successfully", await yanz.popular("tv"))


@router.get("/{series_id}")
async def detail(series_id: SeriesId, yanz: Yanz):
    return success_body("TV series retrieved successfully", await yanz.detail("tv", series_id))


@router.get("/{series_id}/recommendations")
async def recommendations(series_id: SeriesId, yanz: Yanz):
    items = await yanz.recommendations("tv", series_id)
    return success_body("Recommendations retrieved successfully", items)


@router.get("/{series_id}/seasons/{season}")
async def season(series_id: SeriesId, season: Annotated[int, Path(ge=0, le=200)], yanz: Yanz):
    return success_body("Season retrieved successfully", await yanz.season(series_id, season))
