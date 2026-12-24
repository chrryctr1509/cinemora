import asyncio

import httpx
import pytest
import respx

from tests.conftest import BASE

ITEM = {"id": "19995", "title": "Avatar", "type": "movie", "year": 2009,
        "poster": "https://image.tmdb.org/t/p/w500/a.jpg"}
SHOW = {**ITEM, "id": "1399", "title": "GoT", "type": "series"}


def ok(**result):
    return httpx.Response(200, json={"status": True, "result": result})


@respx.mock
def test_lists_are_mapped_and_cached(client):
    route = respx.get(f"{BASE}/populer").mock(return_value=ok(items=[ITEM]))
    for _ in range(2):
        body = client.get("/api/movies/popular").json()
    assert body["data"] == [{"id": 19995, "type": "movie", "title": "Avatar", "year": 2009, "poster_path": "/a.jpg"}]
    assert route.call_count == 1
    assert route.calls.last.request.headers["x-api-key"] == "yanz-key"


@respx.mock
def test_detail_maps_fields_and_drops_players(client):
    respx.get(f"{BASE}/detail").mock(return_value=ok(
        **ITEM, runtime="162 menit", rating=7.6, plot="Pandora", genres=["Action"],
        embed=f"{BASE}/embed?apikey=yanz-key", players=[{"url": "https://player.test/1"}]))
    r = client.get("/api/movies/19995")
    d = r.json()["data"]
    assert (d["runtime"], d["rating"], d["overview"], d["genres"]) == (162, 7.6, "Pandora", ["Action"])
    assert "yanz-key" not in r.text and "player.test" not in r.text


@respx.mock
def test_tv_trending_and_recommendations(client):
    respx.get(f"{BASE}/series").mock(return_value=ok(items=[SHOW]))
    respx.get(f"{BASE}/trending").mock(return_value=ok(items=[ITEM]))
    detail = respx.get(f"{BASE}/detail").mock(return_value=ok(**SHOW, total_seasons=8))
    recs = respx.get(f"{BASE}/rekomendasi").mock(return_value=ok(items=[SHOW]))
    respx.get(f"{BASE}/season").mock(return_value=ok(season=1, episodes=[{"episode": 1, "title": "Winter"}]))
    assert client.get("/api/tv/popular").json()["data"][0]["type"] == "tv"
    assert client.get("/api/movies/trending").json()["data"][0]["title"] == "Avatar"
    assert client.get("/api/tv/1399").json()["data"]["total_seasons"] == 8
    assert detail.calls.last.request.url.params["tipe"] == "series"
    assert client.get("/api/tv/1399/recommendations").json()["data"][0]["title"] == "GoT"
    assert recs.calls.last.request.url.params["tipe"] == "series"
    assert client.get("/api/tv/1399/seasons/1").json()["data"] == {
        "season": 1, "episodes": [{"episode": 1, "title": "Winter"}]}


@respx.mock
def test_search_returns_both_types_with_paging(client):
    route = respx.get(f"{BASE}/search").mock(return_value=ok(
        items=[ITEM, {**SHOW, "poster": None, "year": None}], page=2, total_pages=6, total_results=115))
    body = client.get("/api/search?q=Avatar&page=2").json()
    client.get("/api/search?q=%20avatar%20&page=2")  # same search, must not cost another call
    assert [i["type"] for i in body["data"]] == ["movie", "tv"]
    assert body["meta"] == {"page": 2, "total_pages": 6, "total_results": 115}
    assert route.call_count == 1


@respx.mock
@pytest.mark.parametrize("response,status,code", [
    (httpx.Response(404, json={"error": "secret"}), 404, "NOT_FOUND"),
    (httpx.Response(403, json={"error": "secret"}), 502, "YANZ_INVALID_CREDENTIALS"),
    (httpx.Response(429), 429, "YANZ_RATE_LIMITED"),
    (httpx.Response(500), 502, "YANZ_API_ERROR"),
    (httpx.Response(200, text="<html>"), 502, "YANZ_API_ERROR"),
    (httpx.Response(200, json=[]), 502, "YANZ_API_ERROR"),
    (ok(unexpected=True), 502, "YANZ_API_ERROR"),
])
def test_errors_mapped(client, response, status, code):
    respx.get(f"{BASE}/detail").mock(return_value=response)
    r = client.get("/api/movies/7")
    assert (r.status_code, r.json()["error"]["code"]) == (status, code)
    assert "secret" not in r.text


@respx.mock
def test_timeout_mapped(client):
    respx.get(f"{BASE}/detail").mock(side_effect=httpx.ReadTimeout("slow"))
    assert client.get("/api/movies/7").json()["error"]["code"] == "YANZ_TIMEOUT"


@respx.mock
def test_quota_exhausted_serves_stale_and_stops_calling(client, yanz):
    route = respx.get(f"{BASE}/populer").mock(return_value=ok(items=[ITEM]))
    client.get("/api/movies/popular")
    yanz._ttl = 0  # everything cached is now expired
    route.mock(return_value=httpx.Response(429, headers={"x-quota-remaining": "0", "x-quota-reset": "5000"}))
    for _ in range(3):
        assert client.get("/api/movies/popular").json()["data"][0]["title"] == "Avatar"
    assert route.call_count == 2  # the first fill and a single 429
    assert client.get("/api/movies/1").status_code == 429  # nothing cached: clear error, no request


@respx.mock
def test_simultaneous_requests_share_one_call(yanz):
    route = respx.get(f"{BASE}/trending").mock(return_value=ok(items=[ITEM]))

    async def run():
        await asyncio.gather(*(yanz.trending() for _ in range(5)))

    asyncio.run(run())
    assert route.call_count == 1


@pytest.mark.parametrize("url", [
    "/api/search", "/api/search?q=", "/api/search?q=%20", "/api/search?q=a&page=0",
    "/api/movies/abc", "/api/movies/0", "/api/tv/1/seasons/x",
])
def test_invalid_params_rejected_before_yanz(client, url):
    r = client.get(url)
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"
