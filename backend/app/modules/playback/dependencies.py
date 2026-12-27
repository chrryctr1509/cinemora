from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Request

from app.core.cache import get_cache
from app.core.config import get_settings
from app.modules.library.schemas import load_catalog
from app.modules.library.services.library_service import LibraryService
from app.modules.playback.registry import build_registry
from app.modules.playback.services.playback_service import PlaybackService, Viewer, identify
from app.modules.playback.services.source_probe import SourceProbe
from app.modules.playback.services.telemetry_store import TelemetryStore
from app.modules.rights.schemas import load_rights
from app.modules.rights.services.rights_service import RightsService


@lru_cache
def get_library_service() -> LibraryService:
    return LibraryService(load_catalog())


@lru_cache
def get_telemetry() -> TelemetryStore:
    return TelemetryStore(get_settings().playback_db_path)


@lru_cache
def get_playback_service() -> PlaybackService:
    return PlaybackService(
        get_library_service(),
        RightsService(load_rights()),
        build_registry(get_settings().licensed_cdn_host_list),
        SourceProbe(get_cache()),
        get_telemetry(),
    )


def get_viewer(request: Request) -> Viewer:
    header = get_settings().country_header
    return identify(request.headers.get("user-agent", ""), request.headers.get(header) if header else None)


Playback = Annotated[PlaybackService, Depends(get_playback_service)]
CurrentViewer = Annotated[Viewer, Depends(get_viewer)]
