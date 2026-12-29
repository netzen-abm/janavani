from __future__ import annotations

import pytest

from src.capabilities.civic_case import CivicCaseCapability, CivicCaseCreateRequest
from src.capabilities.consent import ConsentCapability
from src.core.civic_case import CaseEventType, CaseStatus, CaseType
from src.identity.context import IdentityContext
from src.identity.principal import IdentityMode, Principal
from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
from src.storage.repositories.consent import InMemoryConsentRepository


def _identity() -> IdentityContext:
    return IdentityContext(principal=Principal(
        principal_id="citizen:verification-test", identity_mode=IdentityMode.AUTHENTICATED,
        capabilities=frozenset({"JNV-CIVIC-COMPLAINT", "case:write", "case:review", "case:submit", "case:consent"}),
    ), request_id="verification-request-test")


def _resolved_case():
    actor = _identity()
    capability = CivicCaseCapability(InMemoryCivicCaseRepository())
    case = capability.create(CivicCaseCreateRequest(
        case_type=CaseType.COMPLAINT, subject="Streetlight repair", narrative="Streetlight remains broken.",
    ), identity=actor).case
    ConsentCapability(repository=InMemoryConsentRepository(), case_capability=capability).record_submission_consent(
        case.case_id, scope="verification:test", identity=actor, action_id="resolution-verification-consent",
    )
    capability.start_review(case.case_id, identity=actor)
    capability.approve(case.case_id, identity=actor)
    capability.transition(case.case_id, action="case:begin_submission", identity=actor)
    capability.transition(case.case_id, action="case:submit", identity=actor, explicit_user_approval=True)
    capability.transition(case.case_id, action="case:acknowledge", identity=actor, source_ref="ack-evidence-1")
    case = capability.get_owned(case.case_id, identity=actor)
    case.respond(event_id="event-response", occurred_at="2026-09-10T09:00:00Z", actor_id="authority:example")
    capability.save_owned(case, identity=actor)
    case = capability.get_owned(case.case_id, identity=actor)
    case.resolve(event_id="event-authority-resolved", occurred_at="2026-09-10T10:00:00Z", actor_id="authority:example")
    capability.save_owned(case, identity=actor)
    return capability, actor, case.case_id


def test_citizen_verification_is_distinct_from_authority_resolution() -> None:
    capability, actor, case_id = _resolved_case()
    result = capability.transition(
        case_id, action="case:verify_resolution", identity=actor, source_channel="web",
        source_ref="citizen-observation-1",
        notes="Citizen inspected the repair and confirms the issue is resolved.",
    )
    assert result.case.status is CaseStatus.RESOLVED
    assert result.case.citizen_verified_resolution() is True
    assert result.case.events[-1].event_type is CaseEventType.CITIZEN_VERIFIED
    assert result.case.events[-1].event_type is not CaseEventType.CORRECTION
    assert result.case.events[-1].source_ref == "citizen-observation-1"


def test_citizen_can_reopen_an_authority_resolved_case() -> None:
    capability, actor, case_id = _resolved_case()
    result = capability.transition(
        case_id, action="case:reopen_resolution", identity=actor, source_channel="web",
        notes="Repair is incomplete; the original problem remains.",
    )
    assert result.case.status is CaseStatus.FOLLOW_UP
    assert result.case.events[-1].event_type is CaseEventType.CITIZEN_REOPENED
    assert result.case.events[-1].event_type is not CaseEventType.CORRECTION


def test_citizen_verification_requires_resolved_case() -> None:
    actor = _identity()
    capability = CivicCaseCapability(InMemoryCivicCaseRepository())
    case = capability.create(
        CivicCaseCreateRequest(case_type=CaseType.COMPLAINT, subject="Issue", narrative="Still open."),
        identity=actor,
    ).case
    with pytest.raises(ValueError, match="resolved"):
        capability.transition(case.case_id, action="case:verify_resolution", identity=actor)
