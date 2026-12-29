from src.capabilities.civic_case import CivicCaseCapability, CivicCaseCreateRequest
from src.capabilities.consent import ConsentCapability, PURPOSE_DOCUMENT_PREPARATION, PURPOSE_SUBMISSION
from src.core.consent import Consent, ConsentGrantType, ConsentStatus, ConsentIdempotencyConflictError
from src.core.civic_case import CaseEvent, CaseEventType, CaseType, CivicCase
from src.identity.context import IdentityContext
from src.identity.principal import IdentityMode, Principal
from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
from src.storage.repositories.consent import InMemoryConsentRepository
from src.storage.repositories.consent_case_atomic import InMemoryConsentCaseAtomicRepository

def _identity(principal_id="telegram:12345", *capabilities):
    return IdentityContext(principal=Principal(
        principal_id=principal_id, identity_mode=IdentityMode.ANONYMOUS, interface="telegram",
        capabilities=frozenset(capabilities),
    ))

def _case():
    return CivicCase(
        case_id="JV-001", case_type=CaseType.COMPLAINT, subject="Broken streetlight",
        narrative="The streetlight has not worked for three nights.", created_by="telegram:12345",
    )

def test_record_submission_consent_persists_and_advances_owned_case():
    repository, cases = InMemoryConsentRepository(), InMemoryCivicCaseRepository()
    case_capability = CivicCaseCapability(cases)
    atomic = InMemoryConsentCaseAtomicRepository(consent_repository=repository, case_repository=cases)
    capability = ConsentCapability(repository=repository, case_capability=case_capability, atomic_repository=atomic)
    actor = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    case_capability.create(CivicCaseCreateRequest(CaseType.COMPLAINT, "Broken light", "Still dark"), identity=actor)
    result = capability.record_submission_consent(
        "JV-001", scope="office:office-1", identity=actor, action_id="telegram-update:123",
    )
    assert result.consent.purpose == PURPOSE_SUBMISSION
    assert result.consent.scope == ("office:office-1",)
    assert result.consent.grant_type is ConsentGrantType.EXPLICIT and result.consent.is_authorized
    assert result.consent.consent_id in result.case.case.consent_refs
    assert result.case.case.events[-1].event_type is CaseEventType.CONSENT_RECORDED
    repeated = capability.record_submission_consent(
        "JV-001", scope="office:office-1", identity=actor, action_id="telegram-update:123",
    )
    assert repeated.consent.consent_id == result.consent.consent_id

def test_record_document_preparation_consent_is_not_submission_consent():
    repository, cases = InMemoryConsentRepository(), InMemoryCivicCaseRepository()
    case_capability = CivicCaseCapability(cases)
    capability = ConsentCapability(repository=repository, case_capability=case_capability)
    actor = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    case_capability.create(CivicCaseCreateRequest(CaseType.COMPLAINT, "Broken light", "Still dark"), identity=actor)
    result = capability.record_document_preparation_consent(
        "JV-001", scope="citizen_download_and_self_send", identity=actor, action_id="document-action:1",
    )
    assert result.consent.purpose == PURPOSE_DOCUMENT_PREPARATION
    assert result.consent.purpose != PURPOSE_SUBMISSION

def test_record_submission_consent_denies_cross_principal_case():
    cases = InMemoryCivicCaseRepository()
    owner = _identity("telegram:owner", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    cases.save(_case())
    capability = ConsentCapability(repository=InMemoryConsentRepository(), case_capability=CivicCaseCapability(cases))
    with pytest.raises(LookupError):
        capability.record_submission_consent(
            "JV-001", scope="office:office-1",
            identity=_identity("telegram:other", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent"),
            action_id="forged-action",
        )

def test_record_submission_consent_requires_scope():
    cases = InMemoryCivicCaseRepository()
    cases.save(_case())
    owner = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    capability = ConsentCapability(repository=InMemoryConsentRepository(), case_capability=CivicCaseCapability(cases))
    with pytest.raises(ValueError, match="scope"):
        capability.record_submission_consent("JV-001", scope=" ", identity=owner, action_id="action:blank")

def test_document_preparation_scope_does_not_authorize_actual_submission():
    cases, repository = InMemoryCivicCaseRepository(), InMemoryConsentRepository()
    case_capability = CivicCaseCapability(cases)
    actor = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent", "case:submit")
    case = case_capability.create(CivicCaseCreateRequest(CaseType.COMPLAINT, "Broken light", "Still dark"), identity=actor).case
    ConsentCapability(repository=repository, case_capability=case_capability).record_document_preparation_consent(
        case.case_id, scope="citizen_download_and_self_send", identity=actor, action_id="prepare-only",
    )
    from src.capabilities.submission import SubmissionCapability, SubmissionRequest
    from src.storage.repositories.submission import InMemorySubmissionRepository
    submission = SubmissionCapability(case_capability, repository, transport=None,
                                       submission_repository=InMemorySubmissionRepository())
    with pytest.raises(PermissionError):
        submission.submit(
            SubmissionRequest(case.case_id, "doc-1", "authority:test", "citizen_download_and_self_send"),
            identity=actor, explicit_user_approval=True,
        )

def test_concurrent_consent_retries_share_one_versioned_grant_and_case_event():
    from concurrent.futures import ThreadPoolExecutor
    repository, cases = InMemoryConsentRepository(), InMemoryCivicCaseRepository()
    case_capability = CivicCaseCapability(cases)
    actor = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    case_capability.create(CivicCaseCreateRequest(CaseType.COMPLAINT, "Broken light", "Still dark"), identity=actor)
    capabilities = [
        ConsentCapability(repository=repository, case_capability=case_capability),
        ConsentCapability(repository=repository, case_capability=case_capability),
    ]
    def record(capability, action_id):
        return capability.record_submission_consent(
            "JV-001", scope="office:office-1", identity=actor, action_id=action_id
        ).consent.consent_id
    with ThreadPoolExecutor(max_workers=8) as pool:
        result_ids = list(pool.map(lambda i: record(capabilities[i % 2], "same-action"), range(24)))
    assert len(set(result_ids)) == 1
    assert len(repository.list_for_subject("telegram:12345")) == 1
    current = case_capability.get_owned("JV-001", identity=actor)
    assert len([e for e in current.events if e.event_type is CaseEventType.CONSENT_RECORDED]) == 1

def test_private_consent_mutator_remains_unavailable_to_surface_code():
    case_capability = CivicCaseCapability(InMemoryCivicCaseRepository())
    assert not hasattr(case_capability, "add_consent")
    assert hasattr(case_capability, "_apply_verified_consent")

def test_reusing_one_action_id_for_different_scope_fails_closed():
    cases, repository = InMemoryCivicCaseRepository(), InMemoryConsentRepository()
    case_capability = CivicCaseCapability(cases)
    actor = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    case_capability.create(CivicCaseCreateRequest(CaseType.COMPLAINT, "Broken light", "Still dark"), identity=actor)
    capability = ConsentCapability(repository=repository, case_capability=case_capability)
    capability.record_submission_consent("JV-001", scope="office:one", identity=actor, action_id="same-action")
    with pytest.raises(ConsentIdempotencyConflictError):
        capability.record_submission_consent("JV-001", scope="office:two", identity=actor, action_id="same-action")

def test_expired_consent_reconsent_creates_new_grant_version():
    from datetime import UTC, datetime
    repository, cases = InMemoryConsentRepository(), InMemoryCivicCaseRepository()
    case_capability = CivicCaseCapability(cases)
    actor = _identity("telegram:12345", "JNV-CIVIC-COMPLAINT", "case:write", "case:consent")
    case_capability.create(CivicCaseCreateRequest(CaseType.COMPLAINT, "Broken light", "Still dark"), identity=actor)
    capability = ConsentCapability(repository=repository, case_capability=case_capability)
    expired = capability.record_submission_consent(
        "JV-001", scope="office:one", identity=actor, action_id="first-action",
    ).consent
    repository.save(Consent(
        consent_id=expired.consent_id, subject_id=expired.subject_id, purpose=expired.purpose,
        scope=expired.scope, grant_type=expired.grant_type, status=ConsentStatus.REVOKED,
        created_at=expired.created_at, revoked_at=datetime.now(UTC).isoformat(),
    ))
    renewed = capability.record_submission_consent(
        "JV-001", scope="office:one", identity=actor, action_id="second-action",
    ).consent
    assert renewed.consent_id != expired.consent_id
    assert repository.get(expired.consent_id).status is ConsentStatus.REVOKED
    assert repository.get(renewed.consent_id).is_authorized
    repeated = capability.record_submission_consent(
        "JV-001", scope="office:one", identity=actor, action_id="second-action",
    ).consent
    assert repeated.consent_id == renewed.consent_id
