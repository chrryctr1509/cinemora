import json
from datetime import date
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

RIGHTS_PATH = Path(__file__).parent / "rights.json"
ANY_CONTENT = "*"
WORLDWIDE = "WORLDWIDE"


class VerificationStatus(StrEnum):
    APPROVED = "APPROVED"
    PENDING_REVIEW = "PENDING_REVIEW"
    EXPIRED = "EXPIRED"
    REJECTED = "REJECTED"
    UNKNOWN = "UNKNOWN"


class Platform(StrEnum):
    WEB_IOS = "WEB_IOS"
    WEB_ANDROID = "WEB_ANDROID"
    WEB_DESKTOP = "WEB_DESKTOP"


class DistributionScope(StrEnum):
    EMBED = "EMBED"  # official player of the host, in an iframe
    STREAM = "STREAM"  # our player reads the file from the authorized host
    HOST_COPY = "HOST_COPY"  # we serve our own copy


class RightsRecord(BaseModel):
    """One documented right: this content, from this provider.

    A record may be incomplete (that is what PENDING_REVIEW and UNKNOWN are for); whether
    it permits playback is decided only by RightsService, which denies by default.
    """

    model_config = ConfigDict(extra="forbid")

    provider_id: str = Field(pattern=r"^[a-z0-9_]+$")
    # Library slug. "*" describes a whole provider and can never permit playback.
    content_id: str = Field(pattern=r"^(\*|[a-z0-9\-]+)$")
    license_reference: str | None = None
    rights_holder: str | None = None
    allowed_territories: list[str] = []  # ISO 3166-1 alpha-2 codes, or WORLDWIDE
    permitted_platforms: list[Platform] = []
    distribution_scope: list[DistributionScope] = []
    valid_from: date | None = None
    valid_until: date | None = None  # None: no end date
    verification_status: VerificationStatus = VerificationStatus.UNKNOWN
    verified_at: date | None = None
    notes: str = ""


def load_rights(path: Path = RIGHTS_PATH) -> list[RightsRecord]:
    return [RightsRecord.model_validate(r) for r in json.loads(path.read_text(encoding="utf-8"))]
