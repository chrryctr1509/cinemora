from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.library.schemas import load_catalog
from app.modules.library.services.library_service import LibraryService
from app.utils.responses import success_body

router = APIRouter(prefix="/library", tags=["library"])


@lru_cache
def get_service() -> LibraryService:
    return LibraryService(load_catalog())


Svc = Annotated[LibraryService, Depends(get_service)]


@router.get("")
async def list_library(svc: Svc):
    items = svc.list()
    return success_body("Free library retrieved successfully", items, {"total_results": len(items)})


# Fixed path before "/{slug}" so it is not shadowed.
@router.get("/by-film/{film_id}")
async def by_film(film_id: int, svc: Svc):
    return success_body("Library title retrieved successfully", svc.by_film_id(film_id))


@router.get("/{slug}")
async def by_slug(slug: str, svc: Svc):
    return success_body("Library title retrieved successfully", svc.by_slug(slug))
