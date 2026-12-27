from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.responses import HTMLResponse

from app.core.dependencies import get_yanz_service
from app.integrations.yanz.service import MAX_LIST_PAGE, YanzService
from app.utils.responses import success_body

router = APIRouter(prefix="/tv", tags=["tv"])
Yanz = Annotated[YanzService, Depends(get_yanz_service)]
SeriesId = Annotated[int, Path(ge=1)]
Page = Annotated[int, Query(ge=1, le=MAX_LIST_PAGE)]


@router.get("/popular")
async def popular(yanz: Yanz, page: Page = 1):
    items, meta = await yanz.expand("tv", await yanz.popular("tv"), page)
    return success_body("Popular TV series retrieved successfully", items, meta)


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


@router.get("/{series_id}/player", response_class=HTMLResponse)
async def player(
    series_id: SeriesId,
    yanz: Yanz,
    season: Annotated[int, Query(ge=1, le=200)] = 1,
    episode: Annotated[int, Query(ge=1, le=500)] = 1,
    server: Annotated[str, Query(pattern=r"^(vidy|embedmaster|vidsrc|vidlink)$")] = "vidy",
    autoplay: bool = False,
):
    """Proxy the Yanz HTML player for a selected TV episode."""
    html = await yanz.embed("tv", series_id, season=season, episode=episode, server=server, autoplay=autoplay)
    return HTMLResponse(content=html)
