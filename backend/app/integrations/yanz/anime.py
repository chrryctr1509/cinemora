"""Mapping of Yanz anime payloads.

Only catalog metadata is mapped. The upstream player and download links point to a
fan-sub site without documented distribution rights, so they are dropped here and
never cached or sent to the browser.
"""
import re
from typing import Any

from app.integrations.yanz.schemas import AnimeDetail, AnimeEpisode, AnimeSection, AnimeSummary

_POSTER = re.compile(r"^https://i\d\.wp\.com/\S+$")
_TITLE_SUFFIX = re.compile(r"\s+(subtitle indonesia|sub indo)\s*$", re.IGNORECASE)
# Some synopses end with the source site's unrendered promotional template.
_PROMO = re.compile(r"\s*(document\.write\(|\[judul\]).*", re.DOTALL)


def _title(raw: str) -> str:
    return _TITLE_SUFFIX.sub("", raw)


def _poster(raw: str | None) -> str | None:
    return raw if _POSTER.match(raw or "") else None


def summaries(items: list[dict[str, Any]]) -> list[AnimeSummary]:
    unique = {i["slug"]: i for i in items}
    return [
        AnimeSummary(
            slug=slug,
            title=_title(i["title"]),
            poster_url=_poster(i.get("poster")),
            format=i.get("type"),
            label=i.get("episode"),
        )
        for slug, i in unique.items()
    ]


def sections(raw: dict[str, Any]) -> list[AnimeSection]:
    return [AnimeSection(name=s["name"], items=summaries(s["items"])) for s in raw["sections"] if s["items"]]


def detail(raw: dict[str, Any]) -> AnimeDetail:
    return AnimeDetail(
        slug=raw["slug"],
        title=_title(raw["title"]),
        alternative_titles=raw.get("alternative_titles"),
        poster_url=_poster(raw.get("poster")),
        overview=_PROMO.sub("", raw.get("synopsis") or "") or None,
        rating=raw.get("rating") or None,
        status=raw.get("status"),
        format=raw.get("type"),
        studio=raw.get("studio"),
        season=raw.get("season"),
        duration=raw.get("duration"),
        total_episodes=raw.get("total_episodes"),
        genres=raw.get("genres") or [],
        episodes=[
            AnimeEpisode(
                episode=str(e["episode"]),
                slug=e.get("slug"),
                released=e.get("date"),
            )
            for e in raw.get("episodes") or []
        ],
    )
