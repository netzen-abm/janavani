"""Regression tests for shared provider configuration propagation."""
from __future__ import annotations

import pytest

import src.platform.composition_repositories as repositories
from src.platform.surface_repository_graph import get_or_create
from src.storage.provider_composition import ProviderComposition


@pytest.mark.parametrize(
    ("domain", "factory_name"),
    [
        ("consent", "create_consent_repository_for_provider"),
        ("submission", "create_submission_repository_for_provider"),
        ("authority", "create_authority_repository_for_provider"),
        ("document_artifact", "create_artifact_repository_for_provider"),
    ],
)
def test_postgres_dsn_is_propagated_to_supported_repository_factories(
    monkeypatch: pytest.MonkeyPatch,
    domain: str,
    factory_name: str,
) -> None:
    captured = {}

    def fake_factory(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(repositories, factory_name, fake_factory)
    monkeypatch.setenv("JANAVANI_POSTGRES_DSN", "postgresql://test-dsn")
    composition = ProviderComposition.memory_first().with_provider(domain, "postgres")

    if domain == "consent":
        result = repositories.create_consent_repository(provider_composition=composition)
    elif domain == "submission":
        result = repositories.create_submission_repository(provider_composition=composition)
    elif domain == "authority":
        result = repositories.create_authority_repository(provider_composition=composition)
    else:
        result = repositories.create_document_artifact_repository_for_platform(
            provider_composition=composition
        )

    assert result is not None
    assert captured == {"provider": "postgres", "dsn": "postgresql://test-dsn"}


def test_provider_graph_factory_is_lazy_and_runs_once() -> None:
    graph = {}
    calls = []

    def factory():
        calls.append("created")
        return object()

    first = get_or_create(graph, "repository", factory)
    second = get_or_create(graph, "repository", factory)

    assert first is second
    assert calls == ["created"]

def test_atomic_consent_adapter_binds_each_explicit_repository_pair() -> None:
    from src.capabilities.civic_case import CivicCaseCreateRequest
    from src.core.civic_case import CaseType
    from src.identity.context import IdentityContext
    from src.identity.principal import IdentityMode, Principal
    from src.platform.surface_case_composition import create_surface_case_composition
    from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
    from src.storage.repositories.consent import InMemoryConsentRepository

    provider_plan = ProviderComposition.memory_first()
    case_repository_a = InMemoryCivicCaseRepository()
    consent_repository_a = InMemoryConsentRepository()
    case_repository_b = InMemoryCivicCaseRepository()
    consent_repository_b = InMemoryConsentRepository()

    surface_a = create_surface_case_composition(
        provider_composition=provider_plan,
        case_repository=case_repository_a,
        consent_repository=consent_repository_a,
    )
    surface_b = create_surface_case_composition(
        provider_composition=provider_plan,
        case_repository=case_repository_b,
        consent_repository=consent_repository_b,
    )

    def actor(principal_id: str) -> IdentityContext:
        return IdentityContext(principal=Principal(
            principal_id=principal_id,
            identity_mode=IdentityMode.AUTHENTICATED,
            interface="test",
            capabilities=frozenset({"JNV-CIVIC-COMPLAINT", "case:write", "case:consent"}),
        ))

    actor_a = actor("citizen:pair-a")
    actor_b = actor("citizen:pair-b")
    case_a = surface_a.case_capability.create(
        CivicCaseCreateRequest(
            case_type=CaseType.COMPLAINT, subject="Pair A", narrative="Pair A case."
        ),
        identity=actor_a,
        source_channel="test",
    ).case
    case_b = surface_b.case_capability.create(
        CivicCaseCreateRequest(
            case_type=CaseType.COMPLAINT, subject="Pair B", narrative="Pair B case."
        ),
        identity=actor_b,
        source_channel="test",
    ).case

    recorded_a = surface_a.consent_capability.record_document_preparation_consent(
        case_a.case_id,
        scope="citizen_download_and_self_send",
        identity=actor_a,
        action_id="same-provider-plan-pair-a",
    )
    recorded_b = surface_b.consent_capability.record_document_preparation_consent(
        case_b.case_id,
        scope="citizen_download_and_self_send",
        identity=actor_b,
        action_id="same-provider-plan-pair-b",
    )

    assert surface_a.consent_capability._atomic_repository._cases is case_repository_a
    assert surface_a.consent_capability._atomic_repository._consents is consent_repository_a
    assert surface_b.consent_capability._atomic_repository._cases is case_repository_b
    assert surface_b.consent_capability._atomic_repository._consents is consent_repository_b
    assert recorded_a.consent.consent_id in surface_a.case_capability.get_owned(
        case_a.case_id, identity=actor_a
    ).consent_refs
    assert recorded_b.consent.consent_id in surface_b.case_capability.get_owned(
        case_b.case_id, identity=actor_b
    ).consent_refs
    assert consent_repository_a.list_for_subject(actor_b.principal.principal_id) == []
    assert consent_repository_b.list_for_subject(actor_a.principal.principal_id) == []


def test_unsupported_and_mixed_atomic_consent_repository_pairs_fail_closed() -> None:
    import pytest

    from src.platform.composition_repositories import create_consent_case_atomic_repository

    plan = ProviderComposition.memory_first()
    assert create_consent_case_atomic_repository(
        provider_composition=plan,
        consent_repository=object(),
        case_repository=object(),
    ) is None

    mixed_plan = plan.with_provider("consent", "postgres")
    with pytest.raises(ValueError, match="same provider"):
        create_consent_case_atomic_repository(
            provider_composition=mixed_plan,
            consent_repository=object(),
            case_repository=object(),
        )
