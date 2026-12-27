import pytest
from pydantic import ValidationError

from app.modules.library.schemas import CatalogEntry, load_catalog


def _entry(**over):
    base = {"slug": "x", "film_id": 1, "year": 2000, "overview": "o", "title": "X", "source": {"provider": "youtube", "id": "abc_DEF-123"},
            "license": {"name": "CC BY 3.0", "url": "https://creativecommons.org/licenses/by/3.0/"}, "credit": "c"}
    return {**base, **over}


def test_shipped_catalog_is_valid_unique_and_licensed():
    entries = load_catalog()
    assert len(entries) >= 5
    assert all(e.license.url.startswith("https://") and e.license.name for e in entries)
    for e in entries:  # every title is playable exactly one way
        assert (e.embed_url is None) != (e.media_url is None)
        assert (e.embed_url or e.media_url).startswith(("https://www.youtube-nocookie.com/embed/", "https://archive.org/download/"))


def test_embed_urls_are_built_server_side_per_provider():
    assert CatalogEntry(**_entry()).embed_url == "https://www.youtube-nocookie.com/embed/abc_DEF-123?rel=0&playsinline=1"
    assert CatalogEntry(**_entry()).media_url is None
    a = CatalogEntry(**_entry(source={"provider": "archive", "id": "Some_Item-1", "file": "My Film (1922).mp4"}))
    assert a.embed_url is None
    assert a.media_url == "https://archive.org/download/Some_Item-1/My%20Film%20%281922%29.mp4"
    assert a.source_url == "https://archive.org/details/Some_Item-1"


@pytest.mark.parametrize("bad", [
    {"source": {"provider": "youtube", "id": "x/../evil"}},
    {"source": {"provider": "youtube", "id": "a b"}},
    {"source": {"provider": "vimeo", "id": "abc"}},
    {"source": {"provider": "archive", "id": "ok"}},  # archive needs a file
    {"source": {"provider": "youtube", "id": "ok", "file": "a.mp4"}},  # youtube must not have one
    {"source": {"provider": "archive", "id": "ok", "file": "../../etc/passwd"}},
    {"source": {"provider": "archive", "id": "ok", "file": "x.exe"}},
    {"license": {"name": "n", "url": "http://insecure"}},
    {"slug": "Bad Slug"},
    {"unexpected": 1},
])
def test_catalog_rejects_unsafe_or_unknown_entries(bad):
    with pytest.raises(ValidationError):
        CatalogEntry(**_entry(**bad))


def test_list_needs_no_film_api(client):
    body = client.get("/api/library").json()  # no mocked API: any outbound call would fail
    assert body["success"] is True and body["meta"]["total_results"] == len(body["data"]) >= 5
    first = body["data"][0]
    assert first["embed_url"].startswith("https://") and first["poster_path"].startswith("/")
    assert first["year"] == 2008 and first["license"]["name"]
    nosferatu = next(i for i in body["data"] if i["slug"] == "nosferatu-1922")
    assert nosferatu["embed_url"] is None and nosferatu["media_url"].endswith("/Nosferatu%20%281922%29.mp4")


def test_lookup_by_slug_and_film_id_and_404(client):
    assert client.get("/api/library/by-film/10378").json()["data"]["slug"] == "big-buck-bunny"
    assert client.get("/api/library/sintel").status_code == 200
    for url in ("/api/library/nope", "/api/library/by-film/999999999"):
        r = client.get(url)
        assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
