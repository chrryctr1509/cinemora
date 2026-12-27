from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.responses import HTMLResponse

from app.core.dependencies import get_yanz_service
from app.integrations.yanz.service import YanzService
from app.utils.responses import success_body

router = APIRouter(prefix="/anime", tags=["anime"])
Yanz = Annotated[YanzService, Depends(get_yanz_service)]
# Slugs can hold non-ASCII characters (e.g. "ranma-½-2024"), but never URL syntax.
Slug = Annotated[str, Path(max_length=200, pattern=r"^[^\s/?#%:]+$")]


@router.get("/home")
async def home(yanz: Yanz):
    return success_body("Anime sections retrieved successfully", await yanz.anime_home())


@router.get("/latest")
async def latest(yanz: Yanz, page: Annotated[int, Query(ge=1, le=200)] = 1):
    items, meta = await yanz.anime_latest(page)
    return success_body("Latest anime retrieved successfully", items, meta)


@router.get("/search")
async def search(
    yanz: Yanz,
    q: Annotated[str, Query(min_length=1, max_length=200, pattern=r"\S")],
    page: Annotated[int, Query(ge=1, le=50)] = 1,
):
    items, meta = await yanz.anime_search(q, page)
    return success_body("Anime search results retrieved successfully", items, meta)


@router.get("/titles/{slug}")
async def detail(slug: Slug, yanz: Yanz):
    return success_body("Anime retrieved successfully", await yanz.anime_detail(slug))


@router.get("/episodes/{slug}/servers")
async def anime_servers(slug: Slug, yanz: Yanz):
    return success_body("Anime servers retrieved successfully", {"total": await yanz.anime_server_count(slug)})


@router.get("/episodes/{slug}/player", response_class=HTMLResponse)
async def anime_player(
    slug: Annotated[str, Path(max_length=200, pattern=r"^[^\s/?#%:]+$")],
    yanz: Yanz,
    server: Annotated[int, Query(ge=1, le=20)] = 1,
):
    """Proxy the Yanz anime embed HTML; the API key never reaches the browser."""
    html = await yanz.anime_embed(slug, server)
    return HTMLResponse(
        content=html,
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
            # The page only wraps the provider's iframe. It runs on our origin, so no scripts here;
            # this does not restrict the provider's own page inside it.
            "Content-Security-Policy": "script-src 'none'; object-src 'none'",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        },
    )
