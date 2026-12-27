import asyncio
import time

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
def test_stray_429_is_retried_and_does_not_block_others(client):
    stray = httpx.Response(429, headers={"x-ratelimit-remaining": "594", "x-ratelimit-reset": "14"})
    route = respx.get(f"{BASE}/populer").mock(side_effect=[stray, ok(items=[ITEM])])
    assert client.get("/api/movies/popular").status_code == 200
    assert route.call_count == 2

    respx.get(f"{BASE}/detail").mock(return_value=stray)
    assert client.get("/api/movies/7").status_code == 429
    respx.get(f"{BASE}/trending").mock(return_value=ok(items=[ITEM]))
    assert client.get("/api/movies/trending").status_code == 200


@respx.mock
def test_exhausted_minute_pauses_only_until_reset(client, yanz):
    respx.get(f"{BASE}/detail").mock(return_value=httpx.Response(
        429, headers={"x-ratelimit-remaining": "0", "x-ratelimit-reset": "14"}))
    before = time.monotonic()
    assert client.get("/api/movies/7").status_code == 429
    assert 13 < yanz._client._limited_until - before < 16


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


@respx.mock
def test_movie_player_returns_html_without_exposing_key(client):
    route = respx.get(f"{BASE}/embed").mock(
        return_value=httpx.Response(200, text="<html><body>player</body></html>",
                                    headers={"content-type": "text/html; charset=utf-8"})
    )
    response = client.get("/api/movies/19995/player?server=vidsrc")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "player" in response.text
    assert route.calls.last.request.url.params["id"] == "19995"
    assert route.calls.last.request.url.params["tipe"] == "movie"
    assert route.calls.last.request.url.params["server"] == "vidsrc"
    assert route.calls.last.request.url.params["apikey"] == "yanz-key"


@respx.mock
def test_tv_player_forwards_episode_and_server(client):
    route = respx.get(f"{BASE}/embed").mock(
        return_value=httpx.Response(200, text="<html><body>episode</body></html>",
                                    headers={"content-type": "text/html"})
    )
    response = client.get("/api/tv/82452/player?season=2&episode=4&server=embedmaster")
    assert response.status_code == 200
    params = route.calls.last.request.url.params
    assert params["id"] == "82452"
    assert params["tipe"] == "series"
    assert params["season"] == "2"
    assert params["episode"] == "4"
    assert params["server"] == "embedmaster"
    assert params["apikey"] == "yanz-key"


def test_player_rejects_unknown_server(client):
    response = client.get("/api/movies/19995/player?server=unknown")
    assert response.status_code == 422


@respx.mock
def test_list_pages_extend_with_unseen_recommendations(client):
    def film(i, **extra):
        return {**ITEM, "id": str(i), "title": f"F{i}", **extra}

    recs = {"1": [film(2), film(3)], "2": [film(3), film(4), film(5, poster=None)]}
    respx.get(f"{BASE}/populer").mock(return_value=ok(items=[film(1), film(2)]))
    route = respx.get(f"{BASE}/rekomendasi").mock(
        side_effect=lambda req: ok(items=recs.get(req.url.params["id"], [])))

    first = client.get("/api/movies/popular").json()
    assert first["meta"] == {"page": 1, "has_more": True} and route.call_count == 0
    second = client.get("/api/movies/popular?page=2").json()
    assert [f["id"] for f in second["data"]] == [3, 4]  # no repeats, no posterless titles
    last = client.get("/api/movies/popular?page=3").json()
    assert last["data"] == [] and last["meta"]["has_more"] is False
    assert route.call_count == 4  # one per title, earlier pages come from the cache
    assert client.get("/api/movies/popular?page=0").status_code == 422


@respx.mock
@pytest.mark.parametrize("url,path", [
    ("https://yanz.test/api/film/embed", "/api/movies/7/player?server=vidy"),
    ("https://yanz.test/api/anime/embed", "/api/anime/episodes/a-1/player"),
])
def test_players_retry_a_busy_source(client, url, path):
    busy = httpx.Response(429, headers={"x-ratelimit-remaining": "493", "x-ratelimit-reset": "3"})
    page = httpx.Response(200, text="<html>ok</html>", headers={"content-type": "text/html"})
    route = respx.get(url).mock(side_effect=[busy, busy, page])
    assert client.get(path).status_code == 200
    assert route.call_count == 3


@respx.mock
def test_bursts_are_spread_out(yanz):
    running = peak = 0

    async def answer(_):
        nonlocal running, peak
        running += 1
        peak = max(peak, running)
        await asyncio.sleep(0.05)
        running -= 1
        return ok(items=[ITEM])

    respx.get(f"{BASE}/rekomendasi").mock(side_effect=answer)

    async def run():
        await asyncio.gather(*(yanz._client.get("/film/rekomendasi", {"id": i}) for i in range(20)))

    asyncio.run(run())
    assert peak == 6


@respx.mock
@pytest.mark.parametrize("path,source,expected", [
    ("movies/7/player?server=vidy&autoplay=true", "https://p.test/7", "https://p.test/7?autoplay=true"),
    ("tv/7/player?server=vidlink&autoplay=true", "https://p.test/7?a=1", "https://p.test/7?a=1&amp;autoplay=true"),
    ("movies/7/player?server=vidsrc&autoplay=true", "https://p.test/7", "https://p.test/7"),
    ("movies/7/player?server=vidy", "https://p.test/7", "https://p.test/7"),
])
def test_player_autoplay_only_when_asked_and_supported(client, path, source, expected):
    respx.get(f"{BASE}/embed").mock(return_value=httpx.Response(
        200, text=f'<html><iframe src="{source}" allow="autoplay"></iframe></html>', headers={"content-type": "text/html"}))
    assert f'<iframe src="{expected}" allow' in client.get(f"/api/{path}").text
