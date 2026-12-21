from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.dependencies import get_tmdb_service
from app.integrations.tmdb.schemas import PersonCredits, PersonDetail
from app.integrations.tmdb.service import TMDBService
from app.utils.responses import success_body

router = APIRouter(prefix="/people", tags=["people"])
Tmdb = Annotated[TMDBService, Depends(get_tmdb_service)]


@router.get("/{person_id}")
async def detail(person_id: int, tmdb: Tmdb):
    return success_body("Person retrieved successfully", await tmdb.get(f"/person/{person_id}", PersonDetail))


@router.get("/{person_id}/credits")
async def credits(person_id: int, tmdb: Tmdb):
    data = await tmdb.get(f"/person/{person_id}/combined_credits", PersonCredits)
    return success_body("Credits retrieved successfully", data)
