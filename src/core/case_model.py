"""Canonical civic case aggregate and lifecycle behavior."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from src.core.case_types import CaseEventType, CaseStatus, CaseType, CITIZEN_VERIFIED_EVENT, CITIZEN_REOPENED_EVENT
from src.core.case_events import CaseEvent
from src.core.case_helpers import confirmed_delivery
from src.core.case_outcomes import CivicCaseOutcomeMixin

@dataclass
class CivicCase(CivicCaseOutcomeMixin):
    case_id: str
    case_type: CaseType
    subject: str
    narrative: str
    created_by: str | None = None
    jurisdiction: dict[str, Any] = field(default_factory=dict)
    related_organisation_id: str | None = None
    related_office_id: str | None = None
    related_official_id: str | None = None
    related_representative_id: str | None = None
    claims: list[dict[str, Any]] = field(default_factory=list)
    evidence_refs: list[str] = field(default_factory=list)
    document_refs: list[str] = field(default_factory=list)
    consent_refs: list[str] = field(default_factory=list)
    status: CaseStatus = CaseStatus.DRAFT
    events: list[CaseEvent] = field(default_factory=list)
    created_at: str | None = None
    updated_at: str | None = None
    version: int = 1

    def edit(self, *, event_id: str, occurred_at: str,
             actor_id: str | None = None, subject: str | None = None,
             narrative: str | None = None) -> CaseEvent:
        self._ensure_editable()
        if subject is not None:
            self.subject = subject.strip()
        if narrative is not None:
            self.narrative = narrative.strip()
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.EDITED, occurred_at, actor_id))

    def start_review(self, *, event_id: str, occurred_at: str, actor_id: str | None = None) -> CaseEvent:
        if self.status not in {CaseStatus.DRAFT, CaseStatus.READY}:
            raise ValueError("Only a draft or ready case can enter review")
        self._ensure_content()
        self.status = CaseStatus.REVIEW
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.REVIEW_STARTED, occurred_at, actor_id))

    def mark_ready(
        self, *, event_id: str, occurred_at: str, source_ref: str,
        actor_id: str | None = None,
    ) -> CaseEvent:
        if self.status is not CaseStatus.REVIEW:
            raise ValueError(f"Cannot approve {self.status.value} case")
        if not source_ref.strip():
            raise ValueError("An exact reviewed-document reference is required")
        self._ensure_content()
        if not self.consent_refs:
            raise PermissionError("Explicit document-delivery consent is required")
        self.status = CaseStatus.READY
        return self._record(CaseEvent(
            event_id, self.case_id, CaseEventType.APPROVED, occurred_at,
            actor_id, source_ref=source_ref,
        ))

    def begin_submission(self, *, event_id: str, occurred_at: str, actor_id: str | None = None, source_channel: str | None = None) -> CaseEvent:
        if self.status is not CaseStatus.READY:
            raise ValueError("Only a ready case can begin submission")
        self.status = CaseStatus.SUBMITTING
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.SUBMITTING, occurred_at, actor_id, source_channel))

    def queue_submission(self, *, event_id: str, occurred_at: str, actor_id: str | None = None, source_channel: str | None = None) -> CaseEvent:
        if self.status is not CaseStatus.SUBMITTING:
            raise ValueError("Only a submitting case can be queued")
        self.status = CaseStatus.QUEUED
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.QUEUED, occurred_at, actor_id, source_channel))

    def add_evidence(self, evidence_id: str, *, event_id: str, occurred_at: str, actor_id: str | None = None, source_channel: str | None = None) -> CaseEvent:
        if self.status in {CaseStatus.CLOSED, CaseStatus.ARCHIVED}:
            raise ValueError("Cannot add evidence to a closed or archived case")
        if evidence_id not in self.evidence_refs:
            self.evidence_refs.append(evidence_id)
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.EVIDENCE_ADDED, occurred_at, actor_id, source_channel, evidence_id))

    def add_document(self, document_id: str, *, event_id: str, occurred_at: str, actor_id: str | None = None, source_channel: str | None = None) -> CaseEvent:
        if self.status is CaseStatus.ARCHIVED:
            raise ValueError("Cannot add a document to an archived case")
        if document_id not in self.document_refs:
            self.document_refs.append(document_id)
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.DOCUMENT_ADDED, occurred_at, actor_id, source_channel, document_id))

    def correct(self, *, event_id: str, occurred_at: str, actor_id: str | None = None, notes: str | None = None) -> CaseEvent:
        if self.status in {CaseStatus.CLOSED, CaseStatus.ARCHIVED}:
            raise ValueError("Closed or archived cases cannot be corrected")
        return self._record(CaseEvent(event_id, self.case_id, CaseEventType.CORRECTION, occurred_at, actor_id, notes=notes))

    def _ensure_content(self) -> None:
        if not self.subject.strip() or not self.narrative.strip():
            raise ValueError("A case requires a subject and narrative")

    def _ensure_editable(self) -> None:
        if self.status in {CaseStatus.SUBMITTING, CaseStatus.QUEUED, CaseStatus.SUBMITTED, CaseStatus.ACKNOWLEDGED,
                           CaseStatus.IN_PROGRESS, CaseStatus.RESPONDED, CaseStatus.RESOLVED, CaseStatus.ESCALATED,
                           CaseStatus.CLOSED, CaseStatus.ARCHIVED}:
            raise ValueError("Case is no longer editable")

    def _record(self, event: CaseEvent) -> CaseEvent:
        if event.case_id != self.case_id:
            raise ValueError("Event belongs to a different case")
        if any(existing.event_id == event.event_id for existing in self.events):
            raise ValueError("Duplicate event id")
        self.events.append(event)
        return event

    def confirmed_delivery(self) -> bool:
        return confirmed_delivery(self.status)
