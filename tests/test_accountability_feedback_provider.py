from src.storage.provider_composition import ProviderComposition
from src.storage.repositories.accountability_feedback import InMemoryAccountabilityFeedbackRepository
from src.storage.repositories.accountability_feedback_provider import (
    create_accountability_feedback_repository,
)


def test_default_accountability_feedback_provider_is_memory() -> None:
    repository = create_accountability_feedback_repository()
    assert isinstance(repository, InMemoryAccountabilityFeedbackRepository)


def test_shared_composition_selects_jsonl_provider(tmp_path) -> None:
    composition = ProviderComposition.memory_first().with_provider(
        "accountability_feedback", "jsonl"
    )

    repository = create_accountability_feedback_repository(
        composition=composition,
        path=tmp_path / "feedback.jsonl",
    )

    assert repository.__class__.__name__ == "JsonlAccountabilityFeedbackRepository"


def test_environment_composition_reads_feedback_provider(monkeypatch):
    monkeypatch.setenv("JANAVANI_ACCOUNTABILITY_FEEDBACK_REPOSITORY_PROVIDER", "postgres")
    composition = ProviderComposition.from_environment()
    assert composition.provider_for("accountability_feedback") == "postgres"


def test_postgres_feedback_provider_requires_dedicated_dsn(monkeypatch):
    import pytest
    from src.storage.repositories.accountability_feedback_provider import (
        AccountabilityFeedbackProviderConfigurationError,
    )

    monkeypatch.delenv("JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN", raising=False)
    composition = ProviderComposition.memory_first().with_provider(
        "accountability_feedback", "postgres"
    )
    with pytest.raises(AccountabilityFeedbackProviderConfigurationError, match="JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN"):
        create_accountability_feedback_repository(composition=composition)
