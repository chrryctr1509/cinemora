from fastapi import APIRouter, Depends

from app.core.dependencies import get_tmdb_service
from app.integrations.tmdb.schemas import Genre
from app.integrations.tmdb.service import TMDBService
from app.utils.responses import success_body

router = APIRouter(prefix="/genres", tags=["genres"])


@router.get("/movie")
async def movie_genres(tmdb: TMDBService = Depends(get_tmdb_service)):
    data = await tmdb.fetch("/genre/movie/list")
    genres = [Genre.model_validate(g) for g in data.get("genres", [])]
    return success_body("Genres retrieved successfully", genres)
