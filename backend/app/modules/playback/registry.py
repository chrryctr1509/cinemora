"""Provider registry: every known provider and, where we have one, its adapter.

An adapter turns a library entry into a source. It makes no rights decision; the
gateway asks RightsService before any adapter runs.
"""
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from app.modules.library.schemas import CatalogEntry
from app.modules.playback.schemas import SourceType
from app.modules.rights.schemas import DistributionScope


@dataclass(frozen=True)
class ResolvedSource:
    url: str
    content_type: str | None = None
    iframe: bool = False


@dataclass(frozen=True)
class Provider:
    id: str
    label: str
    scope: DistributionScope
    adapter: Callable[[CatalogEntry], ResolvedSource | None] | None = None
    # Hosts a source may live on. A leading dot also allows subdomains.
    hosts: tuple[str, ...] = field(default=())
    probe: bool = False  # direct files we can check for 403/404 without fetching them

    def allows_host(self, url: str) -> bool:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
        return parts.scheme == "https" and any(
            host == h.lstrip(".") or (h.startswith(".") and host.endswith(h)) for h in self.hosts
        )


def _youtube(entry: CatalogEntry) -> ResolvedSource | None:
    return ResolvedSource(entry.embed_url, iframe=True) if entry.embed_url else None


def _archive(entry: CatalogEntry) -> ResolvedSource | None:
    return ResolvedSource(entry.media_url) if entry.source.provider == "archive" and entry.media_url else None


def _own_copy(entry: CatalogEntry) -> ResolvedSource | None:
    # Copies are only ever made of files the catalog lists as direct files.
    return ResolvedSource(f"/media/{entry.slug}.mp4") if entry.source.provider == "archive" else None


def _licensed_cdn(entry: CatalogEntry) -> ResolvedSource | None:
    return ResolvedSource(entry.media_url) if entry.source.provider == "licensed_cdn" and entry.media_url else None


def build_registry(cdn_hosts: list[str]) -> dict[str, Provider]:
    """In order of preference: this is also the fallback order."""
    providers = [
        Provider("geflix_media", "GEFLIX", DistributionScope.HOST_COPY, _own_copy),
        Provider("licensed_cdn", "Licensed CDN", DistributionScope.STREAM, _licensed_cdn, tuple(cdn_hosts), probe=True),
        Provider("archive", "Internet Archive", DistributionScope.STREAM, _archive, (".archive.org",), probe=True),
        Provider("youtube", "YouTube", DistributionScope.EMBED, _youtube, ("www.youtube-nocookie.com",)),
        # Reached through Yanz. No documented distribution rights, so no adapter exists.
        Provider("vidy", "Vidy", DistributionScope.EMBED),
        Provider("embedmaster", "EmbedMaster", DistributionScope.EMBED),
        Provider("vidsrc", "VidSrc", DistributionScope.EMBED),
        Provider("vidlink", "VidLink", DistributionScope.EMBED),
    ]
    return {p.id: p for p in providers}


_HLS_TYPES = {"application/vnd.apple.mpegurl", "application/x-mpegurl", "audio/mpegurl"}


def classify(source: ResolvedSource) -> SourceType:
    """Source classifier. An iframe is never treated as a direct video."""
    if source.iframe:
        return SourceType.IFRAME
    mime = (source.content_type or "").split(";")[0].strip().lower()
    path = urlsplit(source.url).path.lower()
    if mime in _HLS_TYPES or (not mime and path.endswith(".m3u8")):
        return SourceType.HLS
    if mime == "video/mp4" or (not mime and path.endswith(".mp4")):
        return SourceType.MP4
    return SourceType.UNKNOWN
