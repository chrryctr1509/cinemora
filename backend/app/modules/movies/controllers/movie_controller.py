from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.responses import HTMLResponse

from app.core.dependencies import get_yanz_service
from app.integrations.yanz.service import MAX_LIST_PAGE, YanzService
from app.utils.responses import success_body

router = APIRouter(prefix="/movies", tags=["movies"])
Yanz = Annotated[YanzService, Depends(get_yanz_service)]
MovieId = Annotated[int, Path(ge=1)]
Page = Annotated[int, Query(ge=1, le=MAX_LIST_PAGE)]


# NOTE: fixed paths are declared before "/{movie_id}" so they are not shadowed.
@router.get("/trending")
async def trending(yanz: Yanz, page: Page = 1):
    items, meta = await yanz.expand("movie", await yanz.trending(), page)
    return success_body("Trending movies retrieved successfully", items, meta)


@router.get("/popular")
async def popular(yanz: Yanz, page: Page = 1):
    items, meta = await yanz.expand("movie", await yanz.popular("movie"), page)
    return success_body("Popular movies retrieved successfully", items, meta)


@router.get("/{movie_id}")
async def detail(movie_id: MovieId, yanz: Yanz):
    return success_body("Movie retrieved successfully", await yanz.detail("movie", movie_id))


@router.get("/{movie_id}/recommendations")
async def recommendations(movie_id: MovieId, yanz: Yanz):
    items = await yanz.recommendations("movie", movie_id)
    return success_body("Recommendations retrieved successfully", items)


@router.get("/{movie_id}/player", response_class=HTMLResponse)
async def player(
    movie_id: MovieId,
    yanz: Yanz,
    server: Annotated[str, Query(pattern=r"^(vidy|embedmaster|vidsrc|vidlink)$")] = "vidy",
    autoplay: bool = False,
):
    """Proxy the Yanz HTML player; the Yanz API key never reaches the browser."""
    html = await yanz.embed("movie", movie_id, server=server, autoplay=autoplay)
    return HTMLResponse(content=html)
