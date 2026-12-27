import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from enum import StrEnum

from app.modules.rights.schemas import (
    ANY_CONTENT,
    WORLDWIDE,
    DistributionScope,
    Platform,
    RightsRecord,
    VerificationStatus,
)

_REFERENCE = re.compile(r"^https://[\w\-]+(\.[\w\-]+)+/\S*$")


class DenyReason(StrEnum):
    LICENSE_UNKNOWN = "LICENSE_UNKNOWN"
    LICENSE_PENDING_REVIEW = "LICENSE_PENDING_REVIEW"
    LICENSE_REJECTED = "LICENSE_REJECTED"
    LICENSE_EXPIRED = "LICENSE_EXPIRED"
    LICENSE_NOT_YET_VALID = "LICENSE_NOT_YET_VALID"
    LICENSE_REFERENCE_INVALID = "LICENSE_REFERENCE_INVALID"
    LICENSE_INCOMPLETE = "LICENSE_INCOMPLETE"
    SCOPE_NOT_ALLOWED = "SCOPE_NOT_ALLOWED"
    TERRITORY_NOT_ALLOWED = "TERRITORY_NOT_ALLOWED"
    PLATFORM_NOT_ALLOWED = "PLATFORM_NOT_ALLOWED"


@dataclass(frozen=True)
class Decision:
    allowed: bool
    status: VerificationStatus
    reason: DenyReason | None = None


_STATUS_REASON = {
    VerificationStatus.PENDING_REVIEW: DenyReason.LICENSE_PENDING_REVIEW,
    VerificationStatus.REJECTED: DenyReason.LICENSE_REJECTED,
    VerificationStatus.EXPIRED: DenyReason.LICENSE_EXPIRED,
    VerificationStatus.UNKNOWN: DenyReason.LICENSE_UNKNOWN,
}


class RightsService:
    """The rights validator. Policy: DENY unless a complete, current APPROVED record matches."""

    def __init__(self, records: list[RightsRecord]):
        self._records = {(r.provider_id, r.content_id): r for r in records}
        if len(self._records) != len(records):
            raise ValueError("Duplicate provider_id + content_id in rights records")

    def check_license(
        self, provider_id: str, content_id: str, scope: DistributionScope, today: date | None = None
    ) -> Decision:
        """Everything that does not depend on who is asking."""
        today = today or datetime.now(UTC).date()
        record = self._records.get((provider_id, content_id))
        if record is None:
            wide = self._records.get((provider_id, ANY_CONTENT))
            status = wide.verification_status if wide else VerificationStatus.UNKNOWN
            # Provider-wide records only explain a denial; rights are cleared per title.
            if status is VerificationStatus.APPROVED:
                status = VerificationStatus.UNKNOWN
            return Decision(False, status, _STATUS_REASON[status])

        status = record.verification_status
        if status is not VerificationStatus.APPROVED:
            return Decision(False, status, _STATUS_REASON[status])
        if record.valid_until and today > record.valid_until:
            return Decision(False, VerificationStatus.EXPIRED, DenyReason.LICENSE_EXPIRED)

        def deny(reason: DenyReason) -> Decision:
            return Decision(False, status, reason)

        if not _REFERENCE.match(record.license_reference or ""):
            return deny(DenyReason.LICENSE_REFERENCE_INVALID)
        if not (record.rights_holder and record.verified_at and record.valid_from):
            return deny(DenyReason.LICENSE_INCOMPLETE)
        if today < record.valid_from:
            return deny(DenyReason.LICENSE_NOT_YET_VALID)
        if scope not in record.distribution_scope:
            return deny(DenyReason.SCOPE_NOT_ALLOWED)
        return Decision(True, status)

    def check(
        self,
        provider_id: str,
        content_id: str,
        scope: DistributionScope,
        platform: Platform,
        territory: str | None,
        today: date | None = None,
    ) -> Decision:
        """Full check for one viewer. An unknown territory only passes a worldwide license."""
        decision = self.check_license(provider_id, content_id, scope, today)
        if not decision.allowed:
            return decision
        record = self._records[(provider_id, content_id)]
        if WORLDWIDE not in record.allowed_territories and territory not in record.allowed_territories:
            return Decision(False, decision.status, DenyReason.TERRITORY_NOT_ALLOWED)
        if platform not in record.permitted_platforms:
            return Decision(False, decision.status, DenyReason.PLATFORM_NOT_ALLOWED)
        return decision
