from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_yanz_service
from app.integrations.yanz.service import YanzService
from app.utils.responses import success_body

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
async def search(
    yanz: Annotated[YanzService, Depends(get_yanz_service)],
    q: Annotated[str, Query(min_length=1, max_length=200, pattern=r"\S")],
    page: Annotated[int, Query(ge=1, le=500)] = 1,
):
    """Movies and TV series matching a title."""
    items, meta = await yanz.search(q, page)
    return success_body("Search results retrieved successfully", items, meta)
