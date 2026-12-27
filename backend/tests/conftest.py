import pytest
from fastapi.testclient import TestClient

from app.core.cache import Cache
from app.core.dependencies import get_yanz_service
from app.integrations.yanz.client import YanzClient
from app.integrations.yanz.service import YanzService
from app.main import app

BASE = "https://yanz.test/api/film"


@pytest.fixture(autouse=True)
def no_retry_wait(monkeypatch):
    monkeypatch.setattr("app.integrations.yanz.client._RETRY_DELAYS", (0, 0, 0))


@pytest.fixture
def yanz():
    # Unreachable Redis -> exercises the local fallback without needing a server.
    cache = Cache("redis://127.0.0.1:1/0")
    return YanzService(YanzClient("yanz-key", "https://yanz.test/api"), cache, ttl=60)


@pytest.fixture
def client(yanz):
    app.dependency_overrides[get_yanz_service] = lambda: yanz
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
