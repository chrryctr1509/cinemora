import logging
import re
import uuid
from dataclasses import dataclass

from app.core.exceptions import AppError, NotFoundError
from app.modules.library.schemas import CatalogEntry
from app.modules.library.services.library_service import LibraryService
from app.modules.playback.registry import Provider, ResolvedSource, classify
from app.modules.playback.schemas import PlaybackGrant, PlaybackSource, SourceAccess, SourceType
from app.modules.playback.services.source_probe import SourceProbe
from app.modules.playback.services.telemetry_store import TelemetryStore
from app.modules.rights.schemas import Platform
from app.modules.rights.services.rights_service import DenyReason, RightsService

logger = logging.getLogger("cinemora")

_MEDIA_PATH = re.compile(r"/media/([a-z0-9\-]+)\.mp4")


class PlaybackDeniedError(AppError):
    status_code, code = 403, "SOURCE_NOT_APPROVED"
    message = "This title is not available for playback"

    def __init__(self, reason: DenyReason):
        super().__init__()
        self.code = reason.value


class SourceUnavailableError(AppError):
    status_code, code, message = 503, "SOURCE_UNAVAILABLE", "The video source is unavailable right now"


@dataclass(frozen=True)
class Viewer:
    platform: Platform
    browser: str
    territory: str | None = None


def identify(user_agent: str, territory: str | None = None) -> Viewer:
    """Coarse on purpose. iPadOS Safari presents itself as a Mac, so it counts as desktop."""
    if re.search(r"iPhone|iPad|iPod", user_agent):
        platform = Platform.WEB_IOS
    elif "Android" in user_agent:
        platform = Platform.WEB_ANDROID
    else:
        platform = Platform.WEB_DESKTOP
    names = (("Edg", "Edge"), ("Firefox|FxiOS", "Firefox"), ("Chrome|CriOS", "Chrome"), ("Safari", "Safari"))
    browser = next((name for pattern, name in names if re.search(pattern, user_agent)), "Other")
    code = (territory or "").strip().upper()
    return Viewer(platform, browser, code if re.fullmatch(r"[A-Z]{2}", code) else None)


class PlaybackService:
    """Streaming gateway: rights first, then resolve, classify and check the source."""

    def __init__(
        self,
        library: LibraryService,
        rights: RightsService,
        registry: dict[str, Provider],
        probe: SourceProbe,
        telemetry: TelemetryStore,
    ):
        self._library = library
        self._rights = rights
        self._registry = registry
        self._probe = probe
        self._telemetry = telemetry

    def _candidates(self, entry: CatalogEntry) -> list[tuple[Provider, ResolvedSource]]:
        found = [(p, p.adapter(entry)) for p in self._registry.values() if p.adapter]
        return [(p, s) for p, s in found if s]

    def is_available(self, entry: CatalogEntry) -> bool:
        """Whether a license is in place, leaving viewer-specific limits to open()."""
        return any(
            self._rights.check_license(p.id, entry.slug, p.scope).allowed for p, _ in self._candidates(entry)
        )

    async def open(self, content_id: str, viewer: Viewer) -> PlaybackGrant:
        entry = self._library.by_slug(content_id)
        reasons: list[DenyReason] = []
        sources: list[PlaybackSource] = []
        for provider, resolved in self._candidates(entry):
            decision = self._rights.check(provider.id, entry.slug, provider.scope, viewer.platform, viewer.territory)
            if not decision.allowed:
                reasons.append(decision.reason)
                continue
            source_type = classify(resolved)
            own_file = resolved.url.startswith("/media/")
            if source_type is SourceType.UNKNOWN or not (own_file or provider.allows_host(resolved.url)):
                logger.error("Unusable source for %s from %s", entry.slug, provider.id)
                continue
            access = await self._probe.check(provider, resolved.url)
            if access in (SourceAccess.FORBIDDEN, SourceAccess.NOT_FOUND):
                logger.warning("%s for %s from %s", access.value, entry.slug, provider.id)
                continue
            sources.append(PlaybackSource(
                provider_id=provider.id, label=provider.label, source_type=source_type,
                url=resolved.url, access=access,
            ))
        if not sources:
            # A licensed source that is down is a different problem from having no license.
            if reasons and len(reasons) == len(self._candidates(entry)):
                raise PlaybackDeniedError(reasons[0])
            raise SourceUnavailableError()

        grant = PlaybackGrant(session_id=uuid.uuid4().hex, content_id=entry.slug, sources=sources)
        self._telemetry.open_session(
            grant.session_id, entry.slug, viewer.platform.value, viewer.browser,
            {s.provider_id: s.source_type.value for s in sources},
        )
        return grant

    def refuse_external(self, provider_id: str, content_id: str, viewer: Viewer) -> None:
        """The former embed endpoints. Always raises: these providers have no adapter."""
        provider = self._registry[provider_id]
        decision = self._rights.check(provider_id, content_id, provider.scope, viewer.platform, viewer.territory)
        if not decision.allowed:
            raise PlaybackDeniedError(decision.reason)
        raise SourceUnavailableError()

    def authorize_media(self, uri: str, viewer: Viewer) -> None:
        """Called by the web server for every request to a file we host ourselves."""
        match = _MEDIA_PATH.fullmatch(uri.split("?")[0])
        if not match:
            raise NotFoundError()
        entry = self._library.by_slug(match.group(1))
        provider = self._registry["geflix_media"]
        decision = self._rights.check(provider.id, entry.slug, provider.scope, viewer.platform, viewer.territory)
        if not decision.allowed:
            raise PlaybackDeniedError(decision.reason)
