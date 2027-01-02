"""Read and attachment side of the canonical consent capability."""
from __future__ import annotations

from copy import deepcopy

from src.access.authorization import AuthorizationDecision, AuthorizationRequest, authorize
from src.capabilities.civic_case import CivicCaseResult
from src.capabilities.consent_contract import (
    CAPABILITY_ID,
    PURPOSE_DOCUMENT_PREPARATION,
    ConsentResult,
)
from src.core.civic_case import CaseEvent, CaseEventType, CivicCase
from src.core.consent import Consent, ConsentGrantType
from src.identity.context import IdentityContext


class ConsentAccessMixin:
    """Validate, attach and require existing grants without creating new grants."""

    @staticmethod
    def _apply_verified_consent(
        case: CivicCase, consent: Consent, *, identity: IdentityContext
    ) -> CivicCase:
        """Apply one validated, principal-bound consent grant to its Case audit trail."""
        principal_id = identity.principal.principal_id
        if (
            consent.subject_id != principal_id
            or case.created_by != principal_id
            or consent.grant_type is not ConsentGrantType.EXPLICIT
            or not consent.is_authorized
        ):
            raise PermissionError("Only an active, principal-owned explicit grant can be recorded")
        event_id = f"consent-{consent.consent_id}"
        existing = next((event for event in case.events if event.event_id == event_id), None)
        if existing is not None:
            if (
                existing.event_type is not CaseEventType.CONSENT_RECORDED
                or existing.actor_id != principal_id
                or existing.notes != consent.purpose
                or existing.source_ref != consent.proof_ref
                or consent.consent_id not in case.consent_refs
            ):
                raise RuntimeError("Existing consent event does not match its consent reference")
            return case
        if consent.consent_id not in case.consent_refs:
            case.consent_refs.append(consent.consent_id)
        case.updated_at = consent.created_at
        case.events.append(CaseEvent(
            event_id=event_id,
            case_id=case.case_id,
            event_type=CaseEventType.CONSENT_RECORDED,
            occurred_at=consent.created_at,
            actor_id=principal_id,
            source_ref=consent.proof_ref,
            notes=consent.purpose,
        ))
        return case

    @staticmethod
    def _authorize_case_consent(identity: IdentityContext, case_id: str, operation: str) -> None:
        for capability in (CAPABILITY_ID, "case:write"):
            decision = authorize(AuthorizationRequest(
                context=identity,
                capability=capability,
                action="case:consent",
                resource_id=case_id,
            ))
            if decision is not AuthorizationDecision.ALLOW:
                raise PermissionError(f"Identity is not authorized to {operation}")

    def attach_existing_consent(
        self, case_id: str, consent_id: str, *, identity: IdentityContext
    ) -> ConsentResult:
        """Attach only a persisted, active, principal-owned grant for this exact Case."""
        case = self._cases.get_owned(case_id, identity=identity)
        if case is None:
            raise LookupError("Case not found")
        self._authorize_case_consent(identity, case_id, "attach consent")
        consent = self._repository.get(
            consent_id, principal_id=identity.principal.principal_id
        )
        if consent is None or consent.subject_id != identity.principal.principal_id:
            raise LookupError("Consent grant not found")
        if consent.grant_type is not ConsentGrantType.EXPLICIT or not consent.is_authorized:
            raise PermissionError("Consent grant is not active and explicit")
        if not any(
            self._matches_consent_id(consent.consent_id, case_id, consent.purpose, scope)
            for scope in consent.scope
        ):
            raise LookupError("Consent grant not found")

        if self._atomic_repository is None:
            raise RuntimeError("Atomic consent persistence is required; no Case mutation was attempted")
        case_for_write = self._apply_verified_consent(
            deepcopy(case), consent, identity=identity
        )
        persisted = self._atomic_repository.save_consent_and_case(
            consent, case_for_write, principal_id=identity.principal.principal_id
        )
        refreshed = self._cases.get_owned(case_id, identity=identity)
        if refreshed is None:
            raise RuntimeError("Case disappeared after atomic consent attachment")
        return ConsentResult(persisted, CivicCaseResult(refreshed, AuthorizationDecision.ALLOW))

    def require_active_document_preparation_consent(
        self, case_id: str, *, identity: IdentityContext
    ) -> Consent:
        """Require an active, explicit, principal- and Case-bound preparation grant."""
        case = self._cases.get_owned(case_id, identity=identity)
        if case is None:
            raise LookupError("Case not found")
        self._authorize_case_consent(identity, case_id, "approve document preparation")
        principal_id = identity.principal.principal_id
        for consent_id in case.consent_refs:
            consent = self._repository.get(consent_id, principal_id=principal_id)
            if (
                consent is None
                or consent.subject_id != principal_id
                or consent.grant_type is not ConsentGrantType.EXPLICIT
            ):
                continue
            if any(
                consent.authorizes(PURPOSE_DOCUMENT_PREPARATION, scope)
                and self._matches_consent_id(
                    consent.consent_id, case_id, PURPOSE_DOCUMENT_PREPARATION, scope
                )
                for scope in consent.scope
            ):
                return consent
        raise PermissionError(
            "Active explicit document-preparation consent bound to this Case is required"
        )

    
