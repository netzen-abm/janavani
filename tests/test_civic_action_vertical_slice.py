from src.capabilities.civic_action_capability import CivicActionCapability
from src.capabilities.civic_action_vertical_slice import CivicActionVerticalSlice
from src.capabilities.civic_case import CivicCaseCapability, CivicCaseCreateRequest
from src.capabilities.document_review import DocumentReviewCapability, DocumentReviewRequest
from src.capabilities.evidence import EvidenceCapability, EvidenceCreateRequest
from src.capabilities.external_channel import ExternalChannelCapability, ExternalChannelQuery
from src.capabilities.follow_up import FollowUpAction, FollowUpContext, FollowUpStatus
from src.capabilities.submission import SubmissionCapability, SubmissionReceipt, SubmissionRequest
from src.core.authority import AuthorityContact, AuthorityRecord
from src.capabilities.consent import ConsentCapability
from src.core.civic_case import CaseType
from src.core.delivery_channel import ExternalChannel
from src.core.evidence import EvidenceSource
from src.identity.context import IdentityContext
from src.identity.principal import Principal
from src.platform.composition import create_civic_action_vertical_slice
from src.storage.repositories.authority import InMemoryAuthorityRepository
from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
from src.storage.repositories.consent import InMemoryConsentRepository
from src.storage.repositories.document_artifact import InMemoryDocumentArtifactRepository
from src.storage.repositories.document_review import InMemoryDocumentReviewRepository
from src.storage.repositories.evidence import InMemoryEvidenceRepository
from src.storage.repositories.external_channel import InMemoryExternalChannelRepository


class FakeTransport:
    def __init__(self) -> None:
        self.calls = []

    def send(self, *, case, document_id: str, destination_ref: str) -> SubmissionReceipt:
        self.calls.append((case.case_id, document_id, destination_ref))
        return SubmissionReceipt(acknowledgement_ref="ACK-1", notes="Accepted by test transport")


def identity() -> IdentityContext:
    return IdentityContext(
        principal=Principal(
            principal_id="citizen-1",
            interface="test",
            capabilities=frozenset({
                "JNV-CIVIC-COMPLAINT", "case:write", "case:review",
                "case:evidence", "evidence:register", "evidence:read",
                "document:review", "case:submit", "case:consent",
            }),
        )
    )


def build_slice(external_channel_capability: ExternalChannelCapability | None = None):
    cases = InMemoryCivicCaseRepository()
    authorities = InMemoryAuthorityRepository([
        AuthorityRecord(
            authority_id="office-1",
            name="District Officer",
            authority_type="district",
            jurisdiction={"city": "Bengaluru"},
            primary_contact=AuthorityContact(name="District Officer", address="District Office"),
            verification_status="VERIFIED",
        )
    ])
    evidence = InMemoryEvidenceRepository()
    consents = InMemoryConsentRepository()
    reviews = InMemoryDocumentReviewRepository()
    artifacts = InMemoryDocumentArtifactRepository()
    transport = FakeTransport()
    if external_channel_capability is None:
        external_channel_capability = ExternalChannelCapability(InMemoryExternalChannelRepository((
            ExternalChannel(
                channel_id="channel-verified",
                authority_id="office-1",
                channel_type="portal",
                destination_ref="office:office-1",
                jurisdiction="Bengaluru",
                source_ref="source:test-authority-directory",
                verified_at="2026-09-14T10:00:00Z",
            ),
        )))

    case_capability = CivicCaseCapability(cases)
    evidence_capability = EvidenceCapability(evidence, case_capability)
    slice_ = create_civic_action_vertical_slice(
        case_repository=cases,
        authority_repository=authorities,
        consent_repository=consents,
        submission_transport=transport,
        evidence_repository=evidence,
        document_review_repository=reviews,
        artifact_repository=artifacts,
        external_channel_capability=external_channel_capability,
    )

    case = case_capability.create(
        CivicCaseCreateRequest(
            case_type=CaseType.COMPLAINT,
            subject="Road safety issue",
            narrative="A dangerous road condition needs correction.",
            related_office_id="office-1",
        ), identity=identity(), source_channel="test",
    ).case
    return slice_, evidence_capability, consents, transport, case


def test_complete_civic_action_path_uses_shared_boundaries():
    slice_, evidence_capability, consents, transport, case = build_slice()
    actor = identity()

    evidence = evidence_capability.register(EvidenceCreateRequest(
        evidence_type="photo",
        storage_ref="local://photo-1",
        sha256="a" * 64,
        received_at="2026-09-09T10:00:00Z",
        provenance=(EvidenceSource(source_id="capture-1", source_type="citizen"),),
    ), identity=actor)
    slice_.attach_evidence(case.case_id, evidence.evidence_id, identity=actor)

    ConsentCapability(
        repository=consents, case_capability=slice_._deps.case_capability
    ).record_submission_consent(
        case.case_id, scope="office:office-1", identity=actor,
        action_id="vertical-slice-complete-consent",
    )

    prepared = slice_.prepare_document(case.case_id, identity=actor, document_id="doc-1")
    edited = slice_.review_document(
        DocumentReviewRequest("doc-1", body="Corrected citizen narrative.", reason="Citizen correction"),
        identity=actor,
    )
    assert edited.body == "Corrected citizen narrative."
    assert prepared.document_id == "doc-1"

    review_result = slice_.start_review(case.case_id, identity=actor)
    assert review_result.case.status.value == "review"
    ready = slice_.approve(
        case.case_id, identity=actor,
        source_ref="document-approval:v1:" + "a" * 64,
        explicit_user_approval=True,
    )
    assert ready.case.status.value == "ready"

    result = slice_.submit(
        SubmissionRequest(
            case_id=case.case_id,
            document_id="doc-1",
            destination_ref="office:office-1",
            consent_scope="office:office-1",
            source_channel="test",
        ),
        channel_id="channel-verified",
        identity=actor,
        explicit_user_approval=True,
    )

    assert result.case.status.value == "submitted"
    assert result.case.confirmed_delivery() is False
    assert transport.calls == [(case.case_id, "doc-1", "office:office-1")]


def test_vertical_slice_cannot_submit_without_explicit_approval():
    slice_, _, consents, _, case = build_slice()
    actor = identity()
    ConsentCapability(
        repository=consents, case_capability=slice_._deps.case_capability
    ).record_submission_consent(
        case.case_id, scope="office:office-1", identity=actor,
        action_id="vertical-slice-approval-consent",
    )
    slice_.prepare_document(case.case_id, identity=actor, document_id="doc-1")
    slice_.start_review(case.case_id, identity=actor)
    slice_.approve(
        case.case_id, identity=actor, source_ref="document-approval:v1:" + "a" * 64,
        explicit_user_approval=True,
    )

    import pytest
    with pytest.raises(PermissionError):
        slice_.submit(
            SubmissionRequest(case.case_id, "doc-1", "office:office-1", "office:office-1"),
            channel_id="channel-verified",
            identity=actor,
            explicit_user_approval=False,
        )


def test_vertical_slice_exposes_only_verified_external_channels():
    channels = InMemoryExternalChannelRepository((
        ExternalChannel(
            channel_id="channel-verified",
            authority_id="office-1",
            channel_type="portal",
            destination_ref="https://example.gov/submit",
            jurisdiction="Bengaluru",
            source_ref="source:authority-directory",
            verified_at="2026-09-14T10:00:00Z",
        ),
        ExternalChannel(
            channel_id="channel-unverified",
            authority_id="office-1",
            channel_type="email",
            destination_ref="mailto:example@example.gov",
            jurisdiction="Bengaluru",
            source_ref="source:unverified",
            verified_at="2026-09-14T10:00:00Z",
            verification_status="UNVERIFIED",
        ),
    ))
    slice_, _, _, _, _ = build_slice(ExternalChannelCapability(channels))

    discovered = slice_.discover_external_channels(
        ExternalChannelQuery(authority_id="office-1")
    )
    assert [channel.channel_id for channel in discovered] == ["channel-verified"]


def test_vertical_slice_recommends_follow_up_from_canonical_case():
    slice_, _, _, _, case = build_slice()

    recommendation = slice_.recommend_follow_up(FollowUpContext(case=case))

    assert recommendation.action is FollowUpAction.REMINDER
    assert recommendation.status is FollowUpStatus.DUE
    assert recommendation.reason


def test_vertical_slice_rejects_submission_for_different_principal():
    import pytest
    slice_, _, consents, _, case = build_slice()
    owner = identity()
    other = IdentityContext(principal=Principal(
        principal_id="citizen-2", interface="test", capabilities=owner.principal.capabilities
    ))
    ConsentCapability(
        repository=consents, case_capability=slice_._deps.case_capability
    ).record_submission_consent(
        case.case_id, scope="office:office-1", identity=owner,
        action_id="vertical-slice-owner-consent",
    )
    slice_.prepare_document(case.case_id, identity=owner, document_id="doc-owner")
    slice_.start_review(case.case_id, identity=owner)
    slice_.approve(
        case.case_id, identity=owner,
        source_ref="document-approval:v1:" + "a" * 64,
        explicit_user_approval=True,
    )

    with pytest.raises(LookupError):
        slice_.submit(
            SubmissionRequest(case.case_id, "doc-owner", "office:office-1", "office:office-1"),
            channel_id="channel-verified", identity=other, explicit_user_approval=True,
        )


def test_vertical_slice_rejects_forged_execution_context():
    import pytest
    from src.core.execution import CapabilityExecutionContext
    slice_, _, consents, _, case = build_slice()
    actor = identity()
    ConsentCapability(
        repository=consents, case_capability=slice_._deps.case_capability
    ).record_submission_consent(
        case.case_id, scope="office:office-1", identity=actor,
        action_id="vertical-slice-context-consent",
    )
    slice_.prepare_document(case.case_id, identity=actor, document_id="doc-context")
    slice_.start_review(case.case_id, identity=actor)
    slice_.approve(
        case.case_id, identity=actor, source_ref="document-approval:v1:" + "a" * 64,
        explicit_user_approval=True,
    )
    forged = CapabilityExecutionContext.for_capability(
        actor, capability_id="wrong:capability", action="case:submit", surface="test",
        resource_id=case.case_id, side_effect_class="external_side_effect", idempotency_key="forged-key",
    )
    with pytest.raises(ValueError):
        slice_.submit(
            SubmissionRequest(case.case_id, "doc-context", "office:office-1", "office:office-1", idempotency_key="forged-key"),
            channel_id="channel-verified", identity=actor, explicit_user_approval=True,
            execution_context=forged,
        )
