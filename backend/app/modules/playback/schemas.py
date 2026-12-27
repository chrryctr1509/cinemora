from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SourceType(StrEnum):
    HLS = "HLS"
    MP4 = "MP4"
    IFRAME = "IFRAME"
    UNKNOWN = "UNKNOWN"


class SourceAccess(StrEnum):
    OK = "OK"
    FORBIDDEN = "SOURCE_FORBIDDEN"
    NOT_FOUND = "SOURCE_NOT_FOUND"
    UNKNOWN = "UNKNOWN"  # not checked, or the check itself was inconclusive


class PlaybackSource(BaseModel):
    provider_id: str
    label: str
    source_type: SourceType
    url: str
    access: SourceAccess = SourceAccess.UNKNOWN


class PlaybackGrant(BaseModel):
    session_id: str
    content_id: str
    license_status: Literal["APPROVED"] = "APPROVED"
    sources: list[PlaybackSource]


class EventType(StrEnum):
    API_SUCCESS = "API_SUCCESS"
    API_FAILED = "API_FAILED"
    SOURCE_RESOLVED = "SOURCE_RESOLVED"
    SOURCE_UNAVAILABLE = "SOURCE_UNAVAILABLE"
    EMBED_LOADED = "EMBED_LOADED"
    EMBED_FAILED = "EMBED_FAILED"
    PLAYER_INITIALIZED = "PLAYER_INITIALIZED"
    PLAYBACK_STARTED = "PLAYBACK_STARTED"
    FIRST_FRAME = "FIRST_FRAME"
    PLAYBACK_BUFFERING = "PLAYBACK_BUFFERING"
    PLAYBACK_COMPLETED = "PLAYBACK_COMPLETED"
    PLAYBACK_FAILED = "PLAYBACK_FAILED"
    PLAYBACK_UNKNOWN = "PLAYBACK_UNKNOWN"


class PlaybackEvent(BaseModel):
    """Sent by the player. Error details are a fixed code, never free text or a URL."""

    model_config = ConfigDict(extra="forbid")

    session_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    provider_id: str = Field(pattern=r"^[a-z0-9_]{1,40}$")
    event_type: EventType
    error_code: str | None = Field(default=None, pattern=r"^[A-Z0-9_]{1,60}$")
    playback_position: float = Field(default=0, ge=0, le=86400)
