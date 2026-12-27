import re
from enum import StrEnum
from typing import Annotated, Literal, Self
from urllib.parse import unquote, urlsplit

from pydantic import AfterValidator, BaseModel, Field, TypeAdapter, model_validator

UPLOAD_PREFIX = "/preroll/media/"
UPLOAD_NAME = re.compile(r"[0-9a-f]{32}\.(jpg|png|gif|webp|mp4|webm)")


class Page(StrEnum):
    MOVIE = "movie"
    TV = "tv"
    ANIME = "anime"
    WATCH = "watch"


class Kind(StrEnum):
    IMAGE = "image"
    VIDEO = "video"


class Position(StrEnum):
    TOP = "top"
    CENTER = "center"
    BOTTOM = "bottom"


def _web_url(url: str, schemes: tuple[str, ...]) -> bool:
    parts = urlsplit(url)
    return parts.scheme in schemes and bool(parts.hostname)


def _media(url: str) -> str:
    if url.startswith(UPLOAD_PREFIX) and UPLOAD_NAME.fullmatch(url.removeprefix(UPLOAD_PREFIX)):
        return url
    if not _web_url(url, ("https",)):  # http media is blocked on an https page
        raise ValueError("must be an uploaded file or an https URL")
    return url


def _link(url: str) -> str:
    if url and not _web_url(url, ("https", "http")):
        raise ValueError("must be a web address")
    return url


def _path(path: str) -> str:
    """A site path such as "/movies/550"; a final "/*" stands for every page below it."""
    path = unquote(path).rstrip("/") or "/"
    if not re.fullmatch(r"/[^\s?#*]*(?<=/)\*|/[^\s?#*]*", path):
        raise ValueError("must be a path on this site")
    return path


class _AdBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    enabled: bool = True
    width_percent: int = Field(default=100, ge=20, le=100)


class PrerollInput(_AdBase):
    """Plays inside the player before the film."""

    format: Literal["preroll"] = "preroll"
    kind: Kind
    media_url: Annotated[str, Field(max_length=2000), AfterValidator(_media)]
    link_url: Annotated[str, Field(max_length=2000), AfterValidator(_link)] = ""
    pages: set[Page] = Field(min_length=1)
    position: Position = Position.CENTER
    # None lets a video play to its end.
    duration_seconds: int | None = Field(default=None, ge=3, le=300)
    # None means the ad cannot be skipped.
    skip_after_seconds: int | None = Field(default=5, ge=0, le=299)

    @model_validator(mode="after")
    def _check_times(self) -> Self:
        if self.kind is Kind.IMAGE and self.duration_seconds is None:
            raise ValueError("an image needs a duration")
        if None not in (self.duration_seconds, self.skip_after_seconds) and self.skip_after_seconds >= self.duration_seconds:
            raise ValueError("skip must become available before the ad ends")
        return self


class BannerPosition(StrEnum):
    TOP = "top"
    MIDDLE = "middle"
    BOTTOM = "bottom"
    STICKY = "sticky"
    POPUP = "popup"


class Align(StrEnum):
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"


class BannerItem(BaseModel):
    """One column of a banner. Without media the column stays empty."""

    media_url: Annotated[str, Field(max_length=2000), AfterValidator(lambda url: url and _media(url))] = ""
    link_url: Annotated[str, Field(max_length=2000), AfterValidator(_link)] = ""
    span: int = Field(default=12, ge=1, le=12)


class BannerInput(_AdBase):
    """A row of images on the pages themselves, on a grid of 12 columns."""

    format: Literal["banner"]
    paths: list[Annotated[str, Field(max_length=300), AfterValidator(_path)]] = Field(min_length=1, max_length=100)
    items: list[BannerItem] = Field(min_length=1, max_length=6)
    stack_on_phone: bool = True
    position: BannerPosition = BannerPosition.TOP
    align: Align = Align.CENTER
    # None keeps the proportions of the image; otherwise it is cropped to fit.
    height_px: int | None = Field(default=None, ge=40, le=800)

    @model_validator(mode="after")
    def _check_items(self) -> Self:
        media = [item.media_url for item in self.items if item.media_url]
        if not media:
            raise ValueError("a banner needs at least one image")
        if any(url.startswith(UPLOAD_PREFIX) and url.endswith((".mp4", ".webm")) for url in media):
            raise ValueError("a banner must be an image")
        if sum(item.span for item in self.items) > 12:
            raise ValueError("the columns must fit on the grid of 12")
        return self

    def matches(self, path: str) -> bool:
        path = unquote(path).rstrip("/") or "/"
        return any(path == p or (p.endswith("/*") and path.startswith(p[:-1])) for p in self.paths)


class Preroll(PrerollInput):
    id: int


class Banner(BannerInput):
    id: int


AdInput = Annotated[PrerollInput | BannerInput, Field(discriminator="format")]
Ad = Preroll | Banner
_stored = TypeAdapter(Annotated[Ad, Field(discriminator="format")])


def load_ad(ad_id: int, data: dict) -> Ad:
    # Ads saved before banners existed have no format; the first banners had one image and no columns.
    data = {"format": "preroll", **data, "id": ad_id}
    if data["format"] == "banner" and "items" not in data:
        data["items"] = [{"media_url": data["media_url"], "link_url": data["link_url"]}]
    return _stored.validate_python(data)


def media_urls(ad: Ad) -> list[str]:
    return [item.media_url for item in ad.items] if isinstance(ad, Banner) else [ad.media_url]
