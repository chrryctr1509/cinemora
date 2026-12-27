from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response

from app.modules.playback.dependencies import CurrentViewer, Playback, get_telemetry
from app.modules.playback.schemas import PlaybackEvent
from app.modules.playback.services.telemetry_store import TelemetryStore
from app.utils.responses import success_body

router = APIRouter(prefix="/playback", tags=["playback"])


@router.post("/events", status_code=202)
def record_event(event: PlaybackEvent, telemetry: Annotated[TelemetryStore, Depends(get_telemetry)]):
    telemetry.record(event)
    return success_body("Event recorded")


@router.get("/media-access", status_code=204)
def media_access(playback: Playback, viewer: CurrentViewer, x_forwarded_uri: Annotated[str, Header()] = ""):
    """For Caddy's forward_auth in front of /media: 204 allows the file, anything else blocks it."""
    playback.authorize_media(x_forwarded_uri, viewer)
    return Response(status_code=204)


@router.post("/{content_id}")
async def open_playback(content_id: str, playback: Playback, viewer: CurrentViewer):
    """Start a playback session. The only endpoint that hands out video URLs."""
    return success_body("Playback approved", await playback.open(content_id, viewer))
