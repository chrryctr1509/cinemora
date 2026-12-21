from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_envelope_without_services():
    # DB/Redis are not required for unit tests: endpoint must degrade, not crash.
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["data"]["status"] in {"ok", "degraded"}
    assert "meta" in body


def test_unknown_route_uses_error_envelope():
    r = client.get("/api/nope")
    assert r.status_code == 404
    body = r.json()
    assert body == {"success": False, "message": "Not Found", "error": {"code": "NOT_FOUND"}}


def test_health_does_not_leak_token():
    assert "tmdb_access_token" not in client.get("/api/health").text
