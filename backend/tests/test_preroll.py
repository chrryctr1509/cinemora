import json
import os

import pytest

from app.core.config import get_settings
from app.main import app
from app.modules.admin import auth
from app.modules.preroll import controller
from app.modules.preroll.store import PrerollStore

PASSWORD = "correct horse battery"
PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 100
AD = {
    "format": "preroll", "name": "Promo", "kind": "image", "media_url": "https://cdn.test/a.png", "link_url": "https://shop.test",
    "pages": ["movie"], "position": "center", "width_percent": 80, "duration_seconds": 10, "skip_after_seconds": 5,
}


@pytest.fixture
def store(tmp_path):
    return PrerollStore(tmp_path)


@pytest.fixture
def anon(client, store, monkeypatch):
    monkeypatch.setattr(get_settings(), "admin_password", PASSWORD)
    auth._failures.clear()
    app.dependency_overrides[controller.get_store] = lambda: store
    return client


@pytest.fixture
def admin(anon):
    assert anon.post("/api/admin/login", json={"password": PASSWORD}).status_code == 200
    return anon


@pytest.mark.parametrize("method,path", [
    ("GET", "/session"), ("GET", "/preroll"), ("POST", "/preroll"), ("POST", "/preroll/media"),
    ("PUT", "/preroll/1"), ("DELETE", "/preroll/1"),
])
@pytest.mark.parametrize("cookie", [None, "x", "9999999999.bad", "9999999999.é"])
def test_admin_routes_need_a_login(anon, store, method, path, cookie):
    headers = {"cookie": f"{auth.COOKIE}={cookie}".encode()} if cookie else {}
    assert anon.request(method, f"/api/admin{path}", json=AD, headers=headers).status_code == 401
    assert store.all() == [] and not list(store.uploads.iterdir())


def test_cookie_is_protected_and_ends_with_logout_or_a_new_password(anon, monkeypatch):
    cookie = anon.post("/api/admin/login", json={"password": PASSWORD}).headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie and "path=/api/admin" in cookie
    assert anon.get("/api/admin/session").status_code == 200
    monkeypatch.setattr(get_settings(), "admin_password", "another long password")
    assert anon.get("/api/admin/session").status_code == 401
    monkeypatch.setattr(get_settings(), "admin_password", PASSWORD)
    anon.post("/api/admin/logout")
    assert anon.get("/api/admin/session").status_code == 401


def test_session_expires(admin, monkeypatch):
    now = auth.time.time()
    monkeypatch.setattr(auth.time, "time", lambda: now + auth.SESSION_SECONDS + 5)
    assert admin.get("/api/admin/session").status_code == 401


def test_repeated_wrong_passwords_are_blocked_per_visitor(anon):
    def login(password, ip):
        return anon.post("/api/admin/login", json={"password": password}, headers={"x-forwarded-for": ip}).status_code

    assert [login("wrong", "1.1.1.1") for _ in range(6)] == [401] * 5 + [429]
    assert login(PASSWORD, "1.1.1.1") == 429
    assert login(PASSWORD, "2.2.2.2") == 200


@pytest.mark.parametrize("password", ["", "short"])
def test_admin_is_off_without_a_strong_password(anon, monkeypatch, password):
    monkeypatch.setattr(get_settings(), "admin_password", password)
    assert anon.post("/api/admin/login", json={"password": password}).status_code == 503
    assert anon.get("/api/admin/session").status_code == 503


def test_ad_is_shown_only_on_its_pages_while_enabled(admin):
    ad = admin.post("/api/admin/preroll", json=AD).json()["data"]
    shown = admin.get("/api/preroll?page=movie").json()["data"]
    assert shown["skip_after_seconds"] == 5 and shown["width_percent"] == 80
    assert "name" not in shown
    assert admin.get("/api/preroll?page=anime").json()["data"] is None
    assert admin.get("/api/preroll?page=other").status_code == 422

    url = f"/api/admin/preroll/{ad['id']}"
    assert admin.put(url, json={**AD, "enabled": False}).status_code == 200
    assert admin.get("/api/preroll?page=movie").json()["data"] is None
    assert admin.delete(url).status_code == 200
    assert admin.delete(url).status_code == 404
    assert admin.put(url, json=AD).status_code == 404


@pytest.mark.parametrize("change", [
    {"media_url": "javascript:alert(1)"}, {"media_url": "http://cdn.test/a.png"},
    {"media_url": "/preroll/media/../../x.png"}, {"link_url": "javascript:alert(1)"},
    {"pages": []}, {"width_percent": 5}, {"duration_seconds": None},
    {"skip_after_seconds": 10}, {"skip_after_seconds": -1},
])
def test_invalid_ads_are_rejected(admin, change):
    assert admin.post("/api/admin/preroll", json={**AD, **change}).status_code == 422


def test_video_may_play_to_its_end_and_be_unskippable(admin):
    ad = {**AD, "kind": "video", "duration_seconds": None, "skip_after_seconds": None}
    assert admin.post("/api/admin/preroll", json=ad).status_code == 201


def test_upload_is_served_with_ranges_and_removed_when_unused(admin, store):
    data = admin.post("/api/admin/preroll/media", content=PNG).json()["data"]
    assert data["kind"] == "image"
    url = "/api" + data["media_url"]
    assert admin.get(url).content == PNG
    part = admin.get(url, headers={"range": "bytes=0-7"})  # iPhone refuses videos without this
    assert part.status_code == 206 and part.content == PNG[:8]

    ad = admin.post("/api/admin/preroll", json={**AD, "media_url": data["media_url"]}).json()["data"]
    for f in store.uploads.iterdir():
        os.utime(f, (0, 0))
    admin.put(f"/api/admin/preroll/{ad['id']}", json={**AD, "media_url": data["media_url"]})
    assert admin.get(url).status_code == 200
    admin.delete(f"/api/admin/preroll/{ad['id']}")
    assert admin.get(url).status_code == 404


def test_bad_uploads_leave_nothing_behind(admin, store, monkeypatch):
    assert admin.post("/api/admin/preroll/media", content=b"<svg onload=alert(1)>").status_code == 415
    monkeypatch.setattr(controller, "MAX_UPLOAD_BYTES", 50)
    assert admin.post("/api/admin/preroll/media", content=PNG).status_code == 413
    assert not list(store.uploads.iterdir())
    assert admin.get("/api/preroll/media/preroll.db").status_code == 404


BANNER = {
    "format": "banner", "name": "B", "items": [{"media_url": "https://cdn.test/a.png", "link_url": "https://shop.test"}],
    "paths": ["/", "/movies/*", "/anime/ranma-%C2%BD-2024/"], "position": "top", "width_percent": 60,
}


def shown(client, path):
    return client.get("/api/preroll/placements", params={"path": path}).json()["data"]


def test_banner_is_shown_on_its_paths_only(admin):
    ad = admin.post("/api/admin/preroll", json=BANNER).json()["data"]
    assert ad["paths"] == ["/", "/movies/*", "/anime/ranma-½-2024"]
    for path in ("/", "/movies/550", "/movies/550/", "/anime/ranma-%C2%BD-2024"):
        assert [b["position"] for b in shown(admin, path)] == ["top"], path
    for path in ("/movies", "/tv", "/moviesx/1", "/anime/other"):
        assert shown(admin, path) == [], path
    assert shown(admin, "/")[0]["align"] == "center" and shown(admin, "/")[0]["height_px"] is None
    assert "name" not in shown(admin, "/")[0] and "paths" not in shown(admin, "/")[0]
    assert admin.get("/api/preroll?page=movie").json()["data"] is None  # never inside the player

    admin.put(f"/api/admin/preroll/{ad['id']}", json={**BANNER, "enabled": False})
    assert shown(admin, "/") == []


def test_one_banner_per_position(admin):
    for position in ("top", "top", "popup"):
        admin.post("/api/admin/preroll", json={**BANNER, "position": position})
    assert sorted(b["position"] for b in shown(admin, "/")) == ["popup", "top"]


@pytest.mark.parametrize("change", [
    {"paths": []}, {"paths": ["movies"]}, {"paths": ["/a b"]}, {"paths": ["/mov*"]}, {"paths": ["/*/x"]},
    {"paths": ["https://geflix.test/movies"]}, {"position": "center"}, {"align": "up"}, {"height_px": 10},
    {"items": []}, {"items": [{"media_url": ""}]}, {"items": [{"media_url": "javascript:alert(1)"}]},
    {"items": [{"media_url": "https://cdn.test/a.png", "link_url": "javascript:alert(1)"}]},
    {"items": [{"media_url": "https://cdn.test/a.png", "span": 8}, {"media_url": "", "span": 6}]},
    {"items": [{"media_url": "/preroll/media/" + "a" * 32 + ".mp4"}]},
])
def test_invalid_banners_are_rejected(admin, change):
    assert admin.post("/api/admin/preroll", json={**BANNER, **change}).status_code == 422


def test_banner_on_every_page(admin):
    assert admin.post("/api/admin/preroll", json={**BANNER, "paths": ["/*"]}).status_code == 201
    assert shown(admin, "/") and shown(admin, "/movies/550")


def test_ads_saved_before_banners_existed_still_work(admin, store):
    store._db.execute("INSERT INTO ads (data) VALUES (?)", (json.dumps({k: v for k, v in AD.items() if k != "format"}),))
    assert admin.get("/api/preroll?page=movie").json()["data"]["id"] == 1
    assert admin.get("/api/admin/preroll").json()["data"][0]["format"] == "preroll"


def test_columns_keep_their_order_and_uploads(admin, store):
    url = admin.post("/api/admin/preroll/media", content=PNG).json()["data"]["media_url"]
    items = [{"media_url": "https://cdn.test/a.png", "link_url": "", "span": 4}, {"media_url": "", "link_url": "", "span": 2},
             {"media_url": url, "link_url": "https://b.test", "span": 6}]
    ad = admin.post("/api/admin/preroll", json={**BANNER, "items": items}).json()["data"]
    assert shown(admin, "/")[0]["items"] == items
    for f in store.uploads.iterdir():
        os.utime(f, (0, 0))
    admin.put(f"/api/admin/preroll/{ad['id']}", json={**BANNER, "items": items})
    assert admin.get("/api" + url).status_code == 200  # still used by the third column
    admin.put(f"/api/admin/preroll/{ad['id']}", json=BANNER)
    assert admin.get("/api" + url).status_code == 404


def test_banner_saved_before_columns_existed_still_works(admin, store):
    old = {k: v for k, v in BANNER.items() if k != "items"} | {"media_url": "https://cdn.test/old.png", "link_url": ""}
    store._db.execute("INSERT INTO ads (data) VALUES (?)", (json.dumps(old),))
    assert shown(admin, "/")[0]["items"] == [{"media_url": "https://cdn.test/old.png", "link_url": "", "span": 12}]
