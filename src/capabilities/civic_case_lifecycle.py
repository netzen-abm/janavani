"""Civic Case lifecycle operations split from the main capability."""
from __future__ import annotations
from datetime import datetime, timezone
from uuid import uuid4
from src.access.authorization import AuthorizationDecision, AuthorizationRequest, authorize
from src.core.civic_case import CaseEvent, CaseEventType, CivicCase
from src.core.consent import Consent, ConsentGrantType
from src.core.execution import CapabilityExecutionContext
from src.capabilities.civic_case_contract import CivicCaseResult
from src.identity.context import IdentityContext

class CivicCaseLifecycleMixin:
    CAPABILITY_ID = "JNV-CIVIC-COMPLAINT"
    def start_review(
        self, case_id: str, *, identity: IdentityContext,
        subject: str | None = None, narrative: str | None = None,
        execution_context: CapabilityExecutionContext | None = None,
    ) -> CivicCaseResult:
        return self.transition(
            case_id, action="case:start_review", identity=identity,
            subject=subject, narrative=narrative, execution_context=execution_context,
        )

    def approve(
        self, case_id: str, *, identity: IdentityContext,
        subject: str | None = None, narrative: str | None = None,
        execution_context: CapabilityExecutionContext | None = None,
    ) -> CivicCaseResult:
        return self.transition(
            case_id, action="case:mark_ready", identity=identity,
            subject=subject, narrative=narrative, execution_context=execution_context,
        )

    def _apply_verified_consent(
        self, case: CivicCase, consent: Consent, *, identity: IdentityContext
    ) -> CivicCase:
        """Apply a validated, active grant to an owned Case projection."""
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

    def transition(
        self,
        case_id: str,
        *,
        action: str,
        identity: IdentityContext,
        source_channel: str | None = None,
        source_ref: str | None = None,
        notes: str | None = None,
        subject: str | None = None,
        narrative: str | None = None,
        explicit_user_approval: bool = False,
        execution_context: CapabilityExecutionContext | None = None,
    ) -> CivicCaseResult:
        transitions = {
            "case:start_review": ("case:review", CivicCase.start_review, False),
            "case:mark_ready": ("case:write", CivicCase.mark_ready, False),
            "case:begin_submission": ("case:write", CivicCase.begin_submission, False),
            "case:queue_submission": ("case:write", CivicCase.queue_submission, False),
            "case:submit": ("case:write", CivicCase.submit, True),
            "case:report_sent": ("case:write", CivicCase.report_sent_by_citizen, False),
            "case:report_response": ("case:write", CivicCase.report_response_received, False),
            "case:report_no_response": ("case:write", CivicCase.report_no_response, False),
            "case:acknowledge": ("case:write", CivicCase.acknowledge, False),
            "case:verify_resolution": ("case:write", CivicCase.verify_resolution, False),
            "case:reopen_resolution": ("case:write", CivicCase.reopen_after_citizen_verification, False),
        }
        if action not in transitions:
            raise ValueError(f"Unsupported civic case transition: {action}")
        capability, transition_fn, high_risk = transitions[action]
        self._validate_execution_context(execution_context, identity, action=action, resource_id=case_id)
        if subject is not None or narrative is not None:
            if action not in {"case:start_review", "case:mark_ready"}:
                raise ValueError("Transient Case content is valid only for review and readiness")
            if subject is None or narrative is None or not subject.strip() or not narrative.strip():
                raise ValueError("A non-empty subject and narrative are required for this transition")
            case = self._repository.get(
                case_id, principal_id=identity.principal.principal_id
            )
            if case is None or case.created_by != identity.principal.principal_id:
                raise LookupError("Case not found")
            # Request-scoped citizen content is attached only to this in-memory
            # aggregate. It is stripped before the durable lifecycle write below.
            case.subject = subject.strip()
            case.narrative = narrative.strip()
        else:
            case = self._owned(case_id, identity)
        self._require(
            identity, capability, action, resource_id=case.case_id,
            high_risk=high_risk, explicit_user_approval=explicit_user_approval,
        )
        now = datetime.now(timezone.utc).isoformat()
        kwargs: dict[str, object] = {"event_id": f"event-{uuid4().hex}", "occurred_at": now,
                                     "actor_id": identity.principal.principal_id}
        if action in {"case:report_sent", "case:report_response", "case:report_no_response", "case:acknowledge",
                      "case:verify_resolution", "case:reopen_resolution"}:
            kwargs["source_channel"] = source_channel
        if action in {"case:report_response", "case:acknowledge", "case:verify_resolution"}:
            kwargs["source_ref"] = source_ref
            kwargs["notes"] = notes
        if action == "case:reopen_resolution":
            kwargs["notes"] = notes
        transition_fn(case, **kwargs)
        # The durable Case aggregate keeps lifecycle metadata canonical. Citizen-authored
        # request content never enters the CaseContent repository through this transition.
        case.subject = case.case_type.value
        case.narrative = ""
        self._repository.save(case, principal_id=identity.principal.principal_id)
        return CivicCaseResult(case, AuthorizationDecision.ALLOW)

    def _owned(self, case_id: str, identity: IdentityContext) -> CivicCase:
        case = self.get_owned(case_id, identity=identity)
        if case is None:
            raise LookupError("Case not found")
        return case

    @staticmethod
    def _validate_execution_context(
        execution_context: CapabilityExecutionContext | None,
        identity: IdentityContext,
        *,
        action: str,
        resource_id: str | None = None,
    ) -> None:
        """Validate an envelope when a caller supplies one; legacy callers remain compatible."""
        if execution_context is None:
            return
        if execution_context.identity.principal.principal_id != identity.principal.principal_id:
            raise PermissionError("Execution identity does not match the authenticated identity")
        if execution_context.capability_id != CAPABILITY_ID:
            raise ValueError("Execution capability does not match the Civic Case capability")
        if execution_context.action != action:
            raise ValueError("Execution action does not match the Civic Case operation")
        if resource_id is not None and execution_context.resource_id != resource_id:
            raise ValueError("Execution resource does not match the Civic Case resource")

    @staticmethod
    def _require(identity: IdentityContext, capability: str, action: str,
                 resource_id: str | None = None, high_risk: bool = False,
                 explicit_user_approval: bool = False) -> None:
        decision = authorize(AuthorizationRequest(
            context=identity, capability=capability, action=action,
            resource_id=resource_id, risk_level="high" if high_risk else "normal",
            requires_approval=high_risk,
        ))
        if decision is AuthorizationDecision.DENY:
            raise PermissionError("Capability is not authorized")
        if decision is AuthorizationDecision.REQUIRE_APPROVAL and not explicit_user_approval:
            raise PermissionError("Explicit approval required")

    @staticmethod
    def _event(case_id: str, event_type: CaseEventType, identity: IdentityContext, occurred_at: str, source_channel: str | None):
        from src.core.civic_case import CaseEvent
        return CaseEvent(event_id=f"event-{uuid4().hex}", case_id=case_id, event_type=event_type,
                         occurred_at=occurred_at, actor_id=identity.principal.principal_id, source_channel=source_channel)
