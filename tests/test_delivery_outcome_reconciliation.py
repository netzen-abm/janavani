"""Provider-neutral delivery outcome and reconciliation boundary tests."""
from __future__ import annotations

import pytest

from src.capabilities.civic_case import CivicCaseCapability, CivicCaseCreateRequest
from src.capabilities.consent import ConsentCapability
from src.capabilities.submission import SubmissionCapability, SubmissionOutcomeUnknown, SubmissionRequest
from src.core.civic_case import CaseStatus, CaseType
from src.delivery.contract import DeliveryArtifact, DeliveryOutcome, DeliveryReceipt, DeliveryTransportError
from src.identity.context import IdentityContext
from src.identity.principal import IdentityMode, Principal
from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
from src.storage.repositories.consent import InMemoryConsentRepository
from src.storage.repositories.submission import InMemorySubmissionRepository

CASE_CAPABILITY = "JNV-CIVIC-COMPLAINT"
SUBMIT_CAPABILITY = "case:submit"


def _identity() -> IdentityContext:
    return IdentityContext(principal=Principal(
        principal_id="citizen:delivery-outcome-test", identity_mode=IdentityMode.AUTHENTICATED,
        capabilities=frozenset({CASE_CAPABILITY, "case:write", "case:review", SUBMIT_CAPABILITY, "case:evidence", "case:consent"}),
    ), request_id="delivery-outcome-request")


def _prepared():
    cases = CivicCaseCapability(InMemoryCivicCaseRepository())
    consents = InMemoryConsentRepository()
    actor = _identity()
    case = cases.create(CivicCaseCreateRequest(
        case_type=CaseType.COMPLAINT, subject="Road repair", narrative="Road remains damaged.",
    ), identity=actor).case
    ConsentCapability(repository=consents, case_capability=cases).record_submission_consent(
        case.case_id, scope="email:government", identity=actor, action_id="delivery-outcome-consent",
    )
    cases.start_review(case.case_id, identity=actor)
    cases.approve(case.case_id, identity=actor)
    current = cases.get_owned(case.case_id, identity=actor)
    assert current is not None
    current.document_refs.append("doc-delivery-outcome")
    cases.save_owned(current, identity=actor)
    return cases, consents, InMemorySubmissionRepository(), actor, case.case_id


class Resolver:
    def resolve(self, *, artifact_id: str, case_id: str, document_id: str) -> DeliveryArtifact:
        return DeliveryArtifact(
            artifact_id=artifact_id, document_id=document_id, case_id=case_id,
            format="pdf", content=b"approved", content_sha256="a" * 64, media_type="application/pdf",
        )


class UnknownReceiptTransport:
    def deliver(self, request) -> DeliveryReceipt:
        return DeliveryReceipt(outcome=DeliveryOutcome.UNKNOWN, transport_reference="attempt-1")


class FailedReceiptTransport:
    def deliver(self, request) -> DeliveryReceipt:
        return DeliveryReceipt(outcome=DeliveryOutcome.FAILED, transport_reference="attempt-2")


class AmbiguousExceptionTransport:
    def deliver(self, request) -> DeliveryReceipt:
        raise RuntimeError("connection reset after send")


class ExplicitFailedExceptionTransport:
    def deliver(self, request) -> DeliveryReceipt:
        raise DeliveryTransportError("destination rejected request", outcome=DeliveryOutcome.FAILED)


def _request(case_id: str, key: str = "stable-delivery-key") -> SubmissionRequest:
    return SubmissionRequest(
        case_id=case_id, document_id="doc-delivery-outcome", destination_ref="authority:email:test",
        consent_scope="email:government", source_channel="web", artifact_id="artifact-delivery-outcome",
        idempotency_key=key, external_channel_id="channel-verified",
    )
