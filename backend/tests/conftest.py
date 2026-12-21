import pytest
from fastapi.testclient import TestClient

from app.core.cache import Cache, get_cache
from app.core.dependencies import get_tmdb_service
from app.integrations.tmdb.client import TMDBClient
from app.integrations.tmdb.service import TMDBService
from app.main import app

BASE = "https://tmdb.test/3"


@pytest.fixture
def cache():
    # Unreachable Redis -> exercises the in-memory fallback without needing a server.
    c = Cache("redis://127.0.0.1:1/0")
    return c


@pytest.fixture
def client(cache):
    tmdb = TMDBService(TMDBClient("test-token", BASE), cache, ttl=60)
    app.dependency_overrides[get_tmdb_service] = lambda: tmdb
    app.dependency_overrides[get_cache] = lambda: cache
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
