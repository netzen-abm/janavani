"""Canonical, provider- and surface-neutral accountability feedback capability."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from uuid import uuid4

from src.core.accountability_feedback import AccountabilityFeedback, AccountabilityFeedbackRepository
from src.utils.feedback_validators import ContentSanitizationEngine

_OFFICE_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,79}")
_CHANNEL_PATTERN = re.compile(r"[a-z0-9_-]{1,32}")


class AccountabilityFeedbackCapability:
    """Validate and persist citizen feedback without owning transport or UI."""

    def __init__(self, repository: AccountabilityFeedbackRepository):
        self._repository = repository

    def record(
        self,
        *,
        office_id: str,
        rating: int,
        issue: str,
        department_name: str | None = None,
        actor_ref: str | None = None,
        source_channel: str | None = None,
    ) -> AccountabilityFeedback:
        office = str(office_id).strip()
        if not _OFFICE_ID_PATTERN.fullmatch(office):
            raise ValueError("office_id must be a format-valid office identifier")
        try:
            rating_value = int(rating)
        except (TypeError, ValueError) as exc:
            raise ValueError("Rating must be an integer between 1 and 5") from exc
        if not 1 <= rating_value <= 5:
            raise ValueError("Rating must be between 1 and 5")

        department = str(department_name).strip() if department_name is not None else None
        if department == "":
            department = None
        channel = str(source_channel).strip().lower() if source_channel is not None else None
        if channel is not None and not _CHANNEL_PATTERN.fullmatch(channel):
            raise ValueError("source_channel must be a short channel identifier")

        narrative = ContentSanitizationEngine.sanitize_commentary(str(issue))
        if not narrative:
            raise ValueError("Feedback issue is required")
        if not ContentSanitizationEngine.is_safe(narrative):
            raise ValueError("Feedback contains disallowed content")

        feedback = AccountabilityFeedback(
            feedback_id=f"FB-{uuid4().hex}",
            office_id=office,
            rating=rating_value,
            issue=narrative,
            submitted_at=datetime.now(timezone.utc).isoformat(),
            department_name=department,
            actor_ref=actor_ref,
            source_channel=channel,
        )
        return self._repository.save(feedback)

    def list_for_office(self, office_id: str) -> list[AccountabilityFeedback]:
        """Return feedback through the capability-owned read boundary."""
        return self._repository.list_for_office(str(office_id).strip())
