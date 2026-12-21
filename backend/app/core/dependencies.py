from app.core.cache import get_cache
from app.integrations.tmdb.client import get_tmdb_client
from app.integrations.tmdb.service import TMDBService


def get_tmdb_service() -> TMDBService:
    """FastAPI dependency; tests override this to inject a mocked client."""
    return TMDBService(get_tmdb_client(), get_cache())
