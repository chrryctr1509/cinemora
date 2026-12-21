import httpx
import pytest
import respx

from tests.conftest import BASE

MOVIE = {"id": 1, "title": "Dune", "poster_path": None, "backdrop_path": "/b.jpg",
         "release_date": "2021-10-22", "vote_average": 8.0, "genre_ids": [878], "secret_extra": "x"}
PAGE = {"page": 1, "total_pages": 9999, "total_results": 5, "results": [MOVIE]}


@respx.mock
def test_popular_envelope_pagination_and_field_filtering(client):
    route = respx.get(f"{BASE}/movie/popular").mock(return_value=httpx.Response(200, json=PAGE))
    r = client.get("/api/movies/popular?page=2")
    body = r.json()
    assert r.status_code == 200 and body["success"] is True
    assert body["data"][0]["title"] == "Dune"
    assert "secret_extra" not in body["data"][0]
    assert body["meta"]["total_pages"] == 500  # clamped to TMDB's cap
    req = route.calls.last.request
    assert req.headers["authorization"] == "Bearer test-token"
    assert req.url.params["page"] == "2"


@respx.mock
def test_second_request_is_served_from_cache(client):
    route = respx.get(f"{BASE}/movie/top_rated").mock(return_value=httpx.Response(200, json=PAGE))
    client.get("/api/movies/top-rated")
    client.get("/api/movies/top-rated")
    assert route.call_count == 1


@respx.mock
def test_detail_credits_filtering(client):
    respx.get(f"{BASE}/movie/1/credits").mock(return_value=httpx.Response(200, json={
        "id": 1,
        "cast": [{"id": i, "name": f"A{i}", "order": i} for i in range(40)],
        "crew": [{"id": 90, "name": "D", "job": "Director"}, {"id": 91, "name": "G", "job": "Gaffer"}],
    }))
    d = client.get("/api/movies/1/credits").json()["data"]
    assert len(d["cast"]) == 24
    assert [c["job"] for c in d["crew"]] == ["Director"]


@respx.mock
def test_videos_youtube_only_trailer_first(client):
    v = lambda k, site, t, o=False: {"id": k, "key": k, "name": k, "site": site, "type": t, "official": o}
    respx.get(f"{BASE}/movie/1/videos").mock(return_value=httpx.Response(200, json={
        "id": 1, "results": [v("a", "Vimeo", "Trailer"), v("b", "YouTube", "Teaser"), v("c", "YouTube", "Trailer")]}))
    keys = [x["key"] for x in client.get("/api/movies/1/videos").json()["data"]["results"]]
    assert keys == ["c", "b"]


@respx.mock
@pytest.mark.parametrize("status,expected,code", [
    (404, 404, "NOT_FOUND"), (401, 502, "TMDB_INVALID_CREDENTIALS"),
    (429, 429, "TMDB_RATE_LIMITED"), (500, 502, "TMDB_API_ERROR"),
])
def test_tmdb_errors_mapped(client, status, expected, code):
    respx.get(f"{BASE}/movie/7").mock(return_value=httpx.Response(status, json={"status_message": "secret"}))
    r = client.get("/api/movies/7")
    assert r.status_code == expected
    assert r.json() == {"success": False, "message": r.json()["message"], "error": {"code": code}}
    assert "secret" not in r.text


@respx.mock
def test_timeout_mapped(client):
    respx.get(f"{BASE}/movie/7").mock(side_effect=httpx.ReadTimeout("slow"))
    r = client.get("/api/movies/7")
    assert r.status_code == 504 and r.json()["error"]["code"] == "TMDB_TIMEOUT"


@respx.mock
def test_malformed_tmdb_payload_is_502(client):
    respx.get(f"{BASE}/movie/7").mock(return_value=httpx.Response(200, json={"unexpected": True}))
    assert client.get("/api/movies/7").status_code == 502


@pytest.mark.parametrize("url", [
    "/api/movies/popular?page=0", "/api/movies/popular?page=501", "/api/movies/search",
    "/api/movies/search?q=", "/api/movies/discover?genre=abc", "/api/movies/discover?sort_by=evil",
    "/api/movies/discover?min_rating=11", "/api/movies/trending?window=year", "/api/movies/abc",
])
def test_invalid_params_rejected_before_tmdb(client, url):
    r = client.get(url)  # no respx mock: any outbound call would fail the test
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"


@respx.mock
def test_discover_builds_tmdb_params_and_drops_nulls(client):
    route = respx.get(f"{BASE}/discover/movie").mock(return_value=httpx.Response(200, json=PAGE))
    client.get("/api/movies/discover?genre=28,12&year=2020&min_rating=7&sort_by=vote_average.desc")
    p = route.calls.last.request.url.params
    assert p["with_genres"] == "28,12" and p["primary_release_year"] == "2020"
    assert float(p["vote_average.gte"]) == 7 and p["vote_count.gte"] == "50"
    client.get("/api/movies/discover")
    assert "with_genres" not in route.calls.last.request.url.params


@respx.mock
def test_search_trending_genres_tv_people(client):
    respx.get(f"{BASE}/search/movie").mock(return_value=httpx.Response(200, json=PAGE))
    respx.get(f"{BASE}/trending/movie/week").mock(return_value=httpx.Response(200, json=PAGE))
    respx.get(f"{BASE}/genre/movie/list").mock(return_value=httpx.Response(200, json={"genres": [{"id": 28, "name": "Action"}]}))
    respx.get(f"{BASE}/tv/popular").mock(return_value=httpx.Response(200, json={"page": 1, "total_pages": 1, "total_results": 1,
        "results": [{"id": 5, "name": "Show", "first_air_date": "2020-01-01"}]}))
    respx.get(f"{BASE}/person/3").mock(return_value=httpx.Response(200, json={"id": 3, "name": "P"}))
    assert client.get("/api/movies/search?q=dune").json()["data"][0]["id"] == 1
    assert client.get("/api/movies/trending?window=week").status_code == 200
    assert client.get("/api/genres/movie").json()["data"] == [{"id": 28, "name": "Action"}]
    assert client.get("/api/tv/popular").json()["data"][0]["name"] == "Show"
    assert client.get("/api/people/3").json()["data"]["name"] == "P"


def test_missing_token_gives_auth_error(cache):
    from fastapi.testclient import TestClient
    from app.core.dependencies import get_tmdb_service
    from app.integrations.tmdb.client import TMDBClient
    from app.integrations.tmdb.service import TMDBService
    from app.main import app
    app.dependency_overrides[get_tmdb_service] = lambda: TMDBService(TMDBClient("", BASE), cache)
    try:
        with TestClient(app) as c:
            r = c.get("/api/movies/popular")
        assert r.json()["error"]["code"] == "TMDB_INVALID_CREDENTIALS"
    finally:
        app.dependency_overrides.clear()


def _prov(pid, name, prio):
    return {"provider_id": pid, "provider_name": name, "logo_path": f"/{pid}.jpg", "display_priority": prio}


@respx.mock
def test_watch_providers_region_filter_and_priority_sort(client):
    respx.get(f"{BASE}/movie/1/watch/providers").mock(return_value=httpx.Response(200, json={"id": 1, "results": {
        "ID": {"link": "https://tmdb/ID", "flatrate": [_prov(2, "B", 9), _prov(1, "A", 1)], "rent": [_prov(3, "C", 1)]},
        "US": {"link": "https://tmdb/US", "flatrate": [_prov(9, "Z", 1)]},
    }}))
    d = client.get("/api/movies/1/watch-providers").json()["data"]  # default region is ID
    assert d["region"] == "ID" and d["link"] == "https://tmdb/ID"
    assert [p["provider_name"] for p in d["flatrate"]] == ["A", "B"]
    assert [p["provider_name"] for p in d["rent"]] == ["C"]
    assert d["buy"] == [] and d["free"] == []
    us = client.get("/api/movies/1/watch-providers?region=us").json()["data"]
    assert us["region"] == "US" and us["flatrate"][0]["provider_name"] == "Z"


@respx.mock
def test_watch_providers_unavailable_region_is_empty_not_error(client):
    respx.get(f"{BASE}/movie/1/watch/providers").mock(return_value=httpx.Response(200, json={"id": 1, "results": {}}))
    r = client.get("/api/movies/1/watch-providers?region=ID")
    assert r.status_code == 200
    d = r.json()["data"]
    assert d["link"] is None and d["flatrate"] == [] and d["rent"] == []


@pytest.mark.parametrize("region", ["IDN", "1", "I-", ""])
def test_watch_providers_rejects_bad_region(client, region):
    assert client.get(f"/api/movies/1/watch-providers?region={region}").status_code == 422


@respx.mock
def test_watch_providers_lists_other_regions_with_options(client):
    respx.get(f"{BASE}/movie/1/watch/providers").mock(return_value=httpx.Response(200, json={"id": 1, "results": {
        "US": {"flatrate": [_prov(1, "A", 1)]},
        "GB": {"link": "x"},  # region entry with no providers must not be listed
        "AU": {"rent": [_prov(2, "B", 1)]},
    }}))
    d = client.get("/api/movies/1/watch-providers?region=ID").json()["data"]
    assert d["flatrate"] == [] and d["available_regions"] == ["AU", "US"]
