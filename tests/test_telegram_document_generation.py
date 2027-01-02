import asyncio
from types import SimpleNamespace

from conversation.session import clear_ephemeral_issue, clear_session, get_session, set_ephemeral_issue
from conversation.state import get_state
from conversation.constants import COMPLETED, WAITING_FOR_GENERATE
from conversation.steps import consent as consent_step
from conversation.steps import generate
from src.capabilities.civic_case import CivicCaseCapability, CivicCaseCreateRequest
from src.capabilities.consent import (
    ConsentCapability,
    PURPOSE_DOCUMENT_PREPARATION,
    PURPOSE_SUBMISSION,
)
from src.core.civic_case import CaseEventType, CaseStatus, CaseType
from src.identity.context import IdentityContext
from src.identity.principal import IdentityMode, Principal
from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
from src.storage.repositories.consent import InMemoryConsentRepository
from src.capabilities.letter_drafting import LetterDraftRequest


class CaseContentSpy:
    def __init__(self):
        self.hydrated = None
        self.cleared = None

    def hydrate_transient_content(self, case_id, *, identity, subject, narrative):
        self.hydrated = (case_id, identity, subject, narrative)

    def get_owned(self, case_id, *, identity):
        return SimpleNamespace(subject="Streetlight outage", evidence_refs=(), jurisdiction={})

    def clear_transient_content(self, case_id, *, identity):
        self.cleared = (case_id, identity)


class LetterDraftingSpy:
    def __init__(self):
        self.called = None

    def create_draft(self, case_id, request, *, identity, document_id):
        self.called = (case_id, request, identity, document_id)
        return SimpleNamespace(document="draft")


def _dependencies(case_capability, letter_drafting_capability, links=None):
    return generate.TelegramGenerationDependencies(
        case_repository=None,
        case_capability=case_capability,
        consent_capability=None,
        letter_drafting_capability=letter_drafting_capability,
        artifact_repository=None,
        blob_store=None,
        identity_link_repository=links,
    )


def test_artifact_builder_rehydrates_transient_issue_without_durable_case_content(monkeypatch):
    user_id = 775501
    clear_session(user_id)
    set_ephemeral_issue(user_id, "The streetlight has been out for three nights.")
    session = {
        "case_id": "case-test",
        "category": "Streetlight outage",
        "format": "pdf",
        "document_id": "doc-test",
    }
    case_content = CaseContentSpy()
    letter_drafting = LetterDraftingSpy()
    identity = object()
    monkeypatch.setattr(generate, "_identity", lambda user_id, *, links: identity)
    expected = object()
    monkeypatch.setattr(generate, "render_artifact_payload", lambda draft, fmt: expected)

    result = generate.build_canonical_complaint_artifact(
        session,
        dependencies=_dependencies(case_content, letter_drafting, links=object()),
        user_id=user_id,
    )

    assert result is expected
    assert case_content.hydrated == (
        "case-test", identity, "Streetlight outage",
        "The streetlight has been out for three nights.",
    )
    assert letter_drafting.called is not None
    case_id, request, actor, document_id = letter_drafting.called
    assert (case_id, actor, document_id) == ("case-test", identity, "doc-test")
    assert isinstance(request, LetterDraftRequest)
    assert request.template_id == "complaint.general"
    assert request.issue == "The streetlight has been out for three nights."
    clear_ephemeral_issue(user_id)
    clear_session(user_id)


def test_generate_handler_sends_document_then_clears_transient_content(monkeypatch):
    user_id = 775502
    clear_session(user_id)
    set_ephemeral_issue(user_id, "Temporary narrative")
    session = get_session(user_id)
    session["case_id"] = "case-test"
    case_content = CaseContentSpy()
    dependencies = _dependencies(
        case_content, LetterDraftingSpy(), links=object()
    )
    identity = SimpleNamespace(principal=SimpleNamespace(principal_id="citizen-test"))
    payload = SimpleNamespace(content=b"PDF bytes", filename="doc-test.pdf")
    monkeypatch.setattr(
        generate, "build_canonical_complaint_artifact", lambda *args, **kwargs: payload
    )
    monkeypatch.setattr(generate, "_identity", lambda user_id, *, links: identity)

    class Message:
        sent = None

        async def reply_document(self, *, document, caption):
            self.sent = (document, caption)

        async def reply_text(self, text):
            raise AssertionError(f"Unexpected error response: {text}")

    message = Message()
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id), effective_message=message
    )
    context = SimpleNamespace(
        application=SimpleNamespace(bot_data={"telegram_generation_dependencies": dependencies})
    )

    asyncio.run(generate.handle_generate(update, context))

    assert message.sent is not None
    assert "has not transmitted" in message.sent[1]
    assert case_content.cleared == ("case-test", identity)
    assert get_state(user_id) == COMPLETED
    assert get_session(user_id).get("_ephemeral_issue") is None
    clear_session(user_id)



def test_telegram_runtime_and_generation_state_import_cleanly():
    from conversation.constants import WAITING_FOR_GENERATE
    from conversation.state_registry import get_handler
    import src.bot_telegram as telegram_runtime

    assert callable(telegram_runtime.main)
    assert get_handler(WAITING_FOR_GENERATE) is generate.handle_generate

def test_telegram_application_composition_registers_handlers_without_polling(monkeypatch):
    import src.bot_telegram as runtime

    monkeypatch.setattr(runtime.Config, "TELEGRAM_BOT_TOKEN", "test-token")
    application = runtime.build_application()
    assert application.bot_data["surface_case_composition"] is not None
    assert application.bot_data["civic_case_capability"] is application.bot_data[
        "surface_case_composition"
    ].case_capability
    assert (
        application.bot_data["telegram_generation_dependencies"].letter_drafting_capability
        is application.bot_data["surface_case_composition"].letter_drafting_capability
    )
    assert application.bot_data["telegram_generation_dependencies"].identity_link_repository is (
        application.bot_data["identity_link_repository"]
    )
    registered = [
        handler
        for handlers in application.handlers.values()
        for handler in handlers
    ]
    assert len(registered) >= 6
    assert application.running is False
    assert application.bot_data["identity_link_repository"] is (
        application.bot_data["surface_case_composition"].identity_link_repository
    )


def test_telegram_consent_is_document_preparation_only(monkeypatch):
    """The live handler records a preparation grant and leaves the Case in draft."""
    user_id = 775503
    principal_id = "test:telegram-consent"
    clear_session(user_id)
    set_ephemeral_issue(user_id, "The streetlight has been out for three nights.")

    identity = IdentityContext(principal=Principal(
        principal_id=principal_id,
        identity_mode=IdentityMode.ANONYMOUS,
        interface="telegram",
        capabilities=frozenset({
            "JNV-CIVIC-COMPLAINT",
            "case:consent",
            "case:write",
        }),
    ))
    case_repository = InMemoryCivicCaseRepository()
    case_capability = CivicCaseCapability(case_repository)
    created = case_capability.create_shell(
        CivicCaseCreateRequest(
            case_type=CaseType.COMPLAINT,
            subject="Streetlight outage",
            narrative="",
            related_office_id="office-verified",
        ),
        identity=identity,
        source_channel="telegram",
    )
    case_id = created.case.case_id
    consent_repository = InMemoryConsentRepository()
    consent_capability = ConsentCapability(
        repository=consent_repository,
        case_capability=case_capability,
    )
    session = get_session(user_id)
    session.update({
        "case_id": case_id,
        "category": "Streetlight outage",
        "office": {"office_id": "office-verified"},
    })
    dependencies = generate.TelegramGenerationDependencies(
        case_repository=case_repository,
        case_capability=case_capability,
        consent_capability=consent_capability,
        letter_drafting_capability=None,
        artifact_repository=None,
        blob_store=None,
        identity_link_repository=object(),
    )
    monkeypatch.setattr(
        consent_step, "_identity", lambda _user_id, *, links: identity
    )
    generated = []

    async def record_generation(update, context):
        generated.append((update, context))

    monkeypatch.setattr(consent_step, "handle_generate", record_generation)

    class AuthorityCapability:
        def require_verified_destination(self, office_id):
            assert office_id == "office-verified"

    replies = []

    async def reply_text(text):
        replies.append(text)

    message = SimpleNamespace(text="YES", reply_text=reply_text)
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id),
        effective_message=message,
        message=message,
        update_id=99017,
    )
    context = SimpleNamespace(application=SimpleNamespace(bot_data={
        "telegram_generation_dependencies": dependencies,
        "authority_capability": AuthorityCapability(),
    }))

    try:
        asyncio.run(consent_step.handle_consent(update, context))

        # Preparation consent is persisted atomically with a Case audit event,
        # but it must not change the Case lifecycle or authorise submission.
        raw_case = case_repository.get(case_id, principal_id=principal_id)
        owned_case = case_capability.get_owned(case_id, identity=identity)
        grants = consent_repository.list_for_subject(principal_id)
        assert raw_case is not None
        assert raw_case.status is CaseStatus.DRAFT
        assert raw_case.narrative == ""
        assert owned_case is not None
        assert owned_case.narrative == "The streetlight has been out for three nights."
        assert owned_case.status is CaseStatus.DRAFT
        assert len(grants) == 1
        assert grants[0].purpose == PURPOSE_DOCUMENT_PREPARATION
        assert grants[0].purpose != PURPOSE_SUBMISSION
        assert grants[0].consent_id in owned_case.consent_refs
        assert any(
            event.event_type is CaseEventType.CONSENT_RECORDED
            and event.notes == PURPOSE_DOCUMENT_PREPARATION
            for event in owned_case.events
        )
        assert not any(
            event.event_type in {CaseEventType.REVIEW_STARTED, CaseEventType.APPROVED}
            for event in owned_case.events
        )
        assert get_state(user_id) == WAITING_FOR_GENERATE
        assert generated == [(update, context)]
        assert any("review and download only" in reply.lower() for reply in replies)
        assert all("nothing will be sent" in reply.lower() for reply in replies)
    finally:
        case_capability.clear_transient_content(case_id, identity=identity)
        clear_ephemeral_issue(user_id)
        clear_session(user_id)
