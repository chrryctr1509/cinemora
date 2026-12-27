import httpx
import pytest
import respx

from tests.test_yanz import ok

BASE = "https://yanz.test/api/anime"
ITEM = {"title": "Black Clover Subtitle Indonesia", "kind": "episode", "slug": "black-clover-episode-170",
        "url": "https://fansub.test/x", "poster": "https://i2.wp.com/a.jpg?resize=247,350",
        "type": "TV", "episode": "Ep 170"}
CARD = {"slug": "black-clover-episode-170", "title": "Black Clover",
        "poster_url": "https://i2.wp.com/a.jpg?resize=247,350", "format": "TV", "label": "Ep 170"}


@respx.mock
def test_home_maps_sections_and_skips_empty_ones(client):
    respx.get(f"{BASE}/home").mock(return_value=ok(sections=[
        {"name": "Top Rating", "items": [ITEM, ITEM]}, {"name": "Kosong", "items": []}]))
    assert client.get("/api/anime/home").json()["data"] == [{"name": "Top Rating", "items": [CARD]}]


@respx.mock
def test_latest_and_search_are_paged_and_cached(client):
    latest = respx.get(f"{BASE}/latest").mock(return_value=ok(items=[ITEM], has_next=True))
    search = respx.get(f"{BASE}/search").mock(return_value=ok(items=[], has_next=False))
    for _ in range(2):
        body = client.get("/api/anime/latest?page=2").json()
    assert (body["data"], body["meta"]) == ([CARD], {"page": 2, "has_more": True})
    assert latest.call_count == 1
    client.get("/api/anime/search?q=One%20Piece")
    assert client.get("/api/anime/search?q=%20one%20piece").json()["data"] == []
    assert search.call_count == 1


@respx.mock
def test_detail_drops_stream_and_source_links(client):
    respx.get(f"{BASE}/detail").mock(return_value=ok(
        slug="black-clover", title="Black Clover Subtitle Indonesia", rating=8.14, poster="http://evil.test/x.jpg",
        synopsis="Asta", total_episodes=None, genres=["Action"], source="https://fansub.test/a",
        player={"default": "https://stream.test/1"}, downloads=[{"url": "https://stream.test/2"}],
        episodes=[{"episode": "170", "slug": "s", "url": "https://fansub.test/e", "date": "October 5, 2025"}]))
    r = client.get("/api/anime/titles/black-clover")
    d = r.json()["data"]
    assert (d["title"], d["rating"], d["poster_url"], d["total_episodes"]) == ("Black Clover", 8.14, None, None)
    assert d["episodes"] == [{"episode": "170", "slug": "s", "released": "October 5, 2025"}]
    assert "stream.test" not in r.text and "fansub.test" not in r.text


@respx.mock
def test_non_ascii_slug_and_missing_title(client):
    route = respx.get(f"{BASE}/detail").mock(return_value=httpx.Response(404))
    assert client.get("/api/anime/titles/ranma-½-2024").status_code == 404
    assert route.calls.last.request.url.params["slug"] == "ranma-½-2024"


@respx.mock
@pytest.mark.parametrize("raw,clean", [
    ("Asta. [Written by MAL Rewrite] [judul] Saksikan [anchor_kw]", "Asta. [Written by MAL Rewrite]"),
    ("Asta. document.write(document.title); Saksikan\nAnime", "Asta."),
    ("[judul] Saksikan", None),
    (None, None),
])
def test_promotional_text_is_removed_from_synopsis(client, raw, clean):
    respx.get(f"{BASE}/detail").mock(return_value=ok(slug="a", title="A", synopsis=raw))
    assert client.get("/api/anime/titles/a").json()["data"]["overview"] == clean


@pytest.mark.parametrize("path", ["latest?page=0", "latest?page=201", "search", "search?q=%20", "titles/https:x"])
def test_invalid_input_is_rejected(client, path):
    assert client.get(f"/api/anime/{path}").status_code == 422


@respx.mock
def test_anime_player_proxies_html_without_exposing_key(client):
    route = respx.get(f"{BASE}/embed").mock(
        return_value=httpx.Response(
            200,
            text="<html><body>anime player</body></html>",
            headers={"content-type": "text/html; charset=utf-8"},
        )
    )
    response = client.get("/api/anime/episodes/kenja-no-mago-episode-12/player?server=2")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "anime player" in response.text
    params = route.calls.last.request.url.params
    assert params["slug"] == "kenja-no-mago-episode-12"
    assert params["server"] == "2"
    assert params["apikey"] == "yanz-key"
    assert "yanz-key" not in response.text
    assert "script-src 'none'" in response.headers["content-security-policy"]


@respx.mock
def test_server_count_comes_from_the_episode_without_stream_links(client):
    respx.get(f"{BASE}/episode").mock(return_value=ok(
        slug="a-1", player={"total_servers": 2, "default": "https://stream.test/1"}))
    r = client.get("/api/anime/episodes/a-1/servers")
    assert r.json()["data"] == {"total": 2}
    assert "stream.test" not in r.text


@respx.mock
def test_detail_cached_before_slugs_were_kept_is_not_served(client, yanz):
    import asyncio
    import time

    old = {"slug": "a", "title": "A", "episodes": [{"episode": "1", "released": None}]}
    asyncio.run(yanz._cache.set('yanz:/anime/detail:{"slug": "a"}', {"at": time.time(), "data": old}, 60))
    respx.get(f"{BASE}/detail").mock(return_value=ok(slug="a", title="A", episodes=[{"episode": "1", "slug": "a-1"}]))
    assert client.get("/api/anime/titles/a").json()["data"]["episodes"][0]["slug"] == "a-1"
