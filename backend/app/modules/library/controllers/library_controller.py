from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.dependencies import get_tmdb_service
from app.integrations.tmdb.service import TMDBService
from app.modules.library.schemas import CatalogEntry, load_catalog
from app.modules.library.services.library_service import LibraryService
from app.utils.responses import success_body

router = APIRouter(prefix="/library", tags=["library"])


@lru_cache
def _catalog() -> list[CatalogEntry]:
    return load_catalog()


def get_service(tmdb: TMDBService = Depends(get_tmdb_service)) -> LibraryService:
    return LibraryService(tmdb, _catalog())


Svc = Annotated[LibraryService, Depends(get_service)]


@router.get("")
async def list_library(svc: Svc):
    items = await svc.list()
    return success_body("Free library retrieved successfully", items, {"total_results": len(items)})


# Fixed path before "/{slug}" so it is not shadowed.
@router.get("/by-tmdb/{tmdb_id}")
async def by_tmdb(tmdb_id: int, svc: Svc):
    return success_body("Library title retrieved successfully", await svc.by_tmdb_id(tmdb_id))


@router.get("/{slug}")
async def by_slug(slug: str, svc: Svc):
    return success_body("Library title retrieved successfully", await svc.by_slug(slug))
