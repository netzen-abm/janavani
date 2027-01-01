import asyncio
from types import SimpleNamespace

from conversation.session import clear_ephemeral_issue, clear_session, get_session, set_ephemeral_issue
from conversation.state import get_state
from conversation.constants import COMPLETED, WAITING_FOR_GENERATE
from conversation.steps import consent as consent_step
from conversation.steps import generate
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
    """A YES authorises draft preparation, not review approval or external submission."""
    user_id = 775503
    clear_session(user_id)
    set_ephemeral_issue(user_id, "The streetlight has been out for three nights.")
    session = get_session(user_id)
    session.update({
        "case_id": "case-telegram-consent",
        "category": "Streetlight outage",
        "office": {"office_id": "office-verified"},
    })
    identity = object()

    class CaseCapability:
        domain_status = "draft"
        hydrated = None

        def hydrate_transient_content(self, case_id, *, identity, subject, narrative):
            self.hydrated = (case_id, identity, subject, narrative)

    class ConsentCapability:
        document_preparation = None

        def record_document_preparation_consent(self, case_id, **kwargs):
            self.document_preparation = (case_id, kwargs)

        def record_submission_consent(self, *_args, **_kwargs):
            raise AssertionError("Document preparation must never grant submission consent")

    class AuthorityCapability:
        def require_verified_destination(self, office_id):
            assert office_id == "office-verified"

    case_capability = CaseCapability()
    consent_capability = ConsentCapability()
    dependencies = generate.TelegramGenerationDependencies(
        case_repository=None,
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

        assert case_capability.hydrated == (
            "case-telegram-consent",
            identity,
            "Streetlight outage",
            "The streetlight has been out for three nights.",
        )
        assert consent_capability.document_preparation == (
            "case-telegram-consent",
            {
                "scope": "citizen_review_and_download",
                "identity": identity,
                "action_id": "telegram-document-preparation:case-telegram-consent:99017",
            },
        )
        assert case_capability.domain_status == "draft"
        assert get_state(user_id) == WAITING_FOR_GENERATE
        assert generated == [(update, context)]
        assert any("review and download only" in reply.lower() for reply in replies)
        assert all("submission consent" not in reply.lower() for reply in replies)
    finally:
        clear_ephemeral_issue(user_id)
        clear_session(user_id)
