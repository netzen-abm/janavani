"""Provider-neutral repository composition for Janavani surfaces."""
from __future__ import annotations

import os
from src.core.authority import AuthorityRepository
from src.core.evidence import EvidenceRepository
from src.core.submission import SubmissionRepository
from src.storage.provider_composition import ProviderComposition
from src.storage.repositories.accountability_feedback_provider import create_accountability_feedback_repository as create_feedback_repository
from src.storage.repositories.authority import InMemoryAuthorityRepository
from src.storage.repositories.authority_provider import create_authority_repository as create_authority_repository_for_provider
from src.storage.repositories.civic_case import CivicCaseRepository
from src.storage.repositories.consent import ConsentRepository
from src.storage.repositories.consent_provider import create_consent_repository as create_consent_repository_for_provider
from src.storage.repositories.document_review import DocumentReviewRepository
from src.storage.repositories.artifact_provider import create_document_artifact_repository as create_artifact_repository_for_provider
from src.storage.repositories.document_review_provider import create_document_review_repository
from src.storage.repositories.evidence import InMemoryEvidenceRepository
from src.storage.repositories.evidence_provider import create_evidence_repository as create_evidence_repository_for_provider
from src.storage.repositories.external_channel_provider import create_external_channel_repository
from src.storage.repositories.obligation import AuthorityBackedObligationResolver
from src.storage.repositories.provider import create_civic_case_repository
from src.storage.repositories.responsibility import AuthorityBackedResponsibilityResolver
from src.identity.linking import ExternalIdentityLinkRepository, InMemoryExternalIdentityLinkRepository, PostgresExternalIdentityLinkRepository
from src.storage.repositories.submission_provider import create_submission_repository as create_submission_repository_for_provider
from src.storage.repositories.citizen_document_format_provider import create_citizen_document_format_repository as create_citizen_document_format_repository_for_provider

def create_provider_composition() -> ProviderComposition:
    return ProviderComposition.from_environment()

def create_case_repository(*, provider_composition: ProviderComposition | None = None) -> CivicCaseRepository:
    composition = provider_composition or create_provider_composition()
    return create_civic_case_repository(
        composition=composition,
        dsn=os.getenv("JANAVANI_POSTGRES_DSN"),
    )

def create_consent_repository(*, provider_composition: ProviderComposition | None = None) -> ConsentRepository:
    composition = provider_composition or create_provider_composition()
    return create_consent_repository_for_provider(
        provider=composition.provider_for("consent"),
        dsn=os.getenv("JANAVANI_POSTGRES_DSN"),
    )


def create_consent_case_atomic_repository(
    *,
    provider_composition: ProviderComposition,
    consent_repository: ConsentRepository,
    case_repository: CivicCaseRepository,
):
    """Bind atomic consent persistence to this exact Case/Consent repository pair.

    Mixed providers are rejected. Unsupported injected providers fail closed.
    The returned adapter is deliberately not cached by ProviderComposition identity.
    """
    consent_provider = provider_composition.provider_for("consent")
    case_provider = provider_composition.provider_for("civic_case")
    if consent_provider != case_provider:
        raise ValueError(
            "Consent and Civic Case must use the same provider for atomic consent persistence"
        )

    if consent_provider == "memory":
        from src.storage.repositories.consent import InMemoryConsentRepository
        from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
        from src.storage.repositories.consent_case_atomic import InMemoryConsentCaseAtomicRepository

        if isinstance(consent_repository, InMemoryConsentRepository) and isinstance(
            case_repository, InMemoryCivicCaseRepository
        ):
            return InMemoryConsentCaseAtomicRepository(
                consent_repository=consent_repository,
                case_repository=case_repository,
            )
        return None

    if consent_provider == "postgres":
        from src.storage.repositories.postgres_civic_case import PostgresCivicCaseRepository
        from src.storage.repositories.postgres_consent import PostgresConsentRepository
        from src.storage.repositories.postgres_consent_case_atomic import PostgresConsentCaseAtomicRepository

        dsn = os.getenv("JANAVANI_POSTGRES_DSN", "").strip()
        if (
            not dsn
            or not isinstance(case_repository, PostgresCivicCaseRepository)
            or not isinstance(consent_repository, PostgresConsentRepository)
            or getattr(case_repository, "_connection_factory", None) is not None
            or getattr(consent_repository, "_connection_factory", None) is not None
            or getattr(case_repository, "_dsn", None) != dsn
            or getattr(consent_repository, "_dsn", None) != dsn
        ):
            return None
        return PostgresConsentCaseAtomicRepository(dsn=dsn)

    raise ValueError(f"Unsupported atomic consent provider: {consent_provider}")

def create_submission_repository(*, provider_composition: ProviderComposition | None = None) -> SubmissionRepository:
    composition = provider_composition or create_provider_composition()
    return create_submission_repository_for_provider(
        provider=composition.provider_for("submission"),
        dsn=os.getenv("JANAVANI_POSTGRES_DSN"),
    )

def create_document_artifact_repository_for_platform(*, provider_composition: ProviderComposition | None = None):
    composition = provider_composition or create_provider_composition()
    return create_artifact_repository_for_provider(
        provider=composition.provider_for("document_artifact"),
        dsn=os.getenv("JANAVANI_POSTGRES_DSN"),
    )


def create_document_review_repository_for_platform(*, provider_composition: ProviderComposition | None = None) -> DocumentReviewRepository:
    return create_document_review_repository(provider_composition=provider_composition or create_provider_composition())

def create_accountability_feedback_repository(*, provider_composition: ProviderComposition | None = None, path=None):
    composition = provider_composition or create_provider_composition()
    return create_feedback_repository(composition=composition, path=path)

def create_external_channel_repository_for_platform(*, provider_composition: ProviderComposition | None = None):
    return create_external_channel_repository(composition=provider_composition or create_provider_composition())

def create_identity_link_repository(*, provider_composition: ProviderComposition | None = None) -> ExternalIdentityLinkRepository:
    """Select the shared identity-link provider at the composition boundary."""
    composition = provider_composition or create_provider_composition()
    if composition.provider_for("external_identity_links") == "postgres":
        runtime_mode = os.getenv("JANAVANI_RUNTIME_MODE", "development").strip().lower()
        identity_dsn = os.getenv("JANAVANI_IDENTITY_LINKS_DSN", "").strip()
        if runtime_mode == "production" and not identity_dsn:
            raise ValueError(
                "JANAVANI_IDENTITY_LINKS_DSN is required in production; "
                "identity mappings must use a dedicated least-privilege database role"
            )
        dsn = identity_dsn or os.getenv("JANAVANI_POSTGRES_DSN")
        if not dsn:
            raise ValueError(
                "JANAVANI_IDENTITY_LINKS_DSN or JANAVANI_POSTGRES_DSN is required "
                "for PostgreSQL identity persistence"
            )

        def connect():
            try:
                import psycopg
            except ImportError as exc:
                raise RuntimeError("Psycopg 3 is required for PostgreSQL identity persistence") from exc
            return psycopg.connect(dsn)

        return PostgresExternalIdentityLinkRepository(connect)
    return InMemoryExternalIdentityLinkRepository()

def create_authority_repository(*, provider_composition: ProviderComposition | None = None) -> AuthorityRepository:
    composition = provider_composition or create_provider_composition()
    return create_authority_repository_for_provider(
        provider=composition.provider_for("authority"),
        dsn=os.getenv("JANAVANI_POSTGRES_DSN"),
    )

def create_development_authority_repository() -> AuthorityRepository:
    return InMemoryAuthorityRepository()

def create_evidence_repository(*, provider_composition: ProviderComposition | None = None) -> EvidenceRepository:
    composition = provider_composition or create_provider_composition()
    return create_evidence_repository_for_provider(provider=composition.provider_for("evidence"), dsn=os.getenv("JANAVANI_POSTGRES_DSN"))

def create_development_evidence_repository() -> EvidenceRepository:
    return InMemoryEvidenceRepository()

def create_responsibility_resolver(authority_repository: AuthorityRepository):
    return AuthorityBackedResponsibilityResolver(authority_repository)

def create_obligation_resolver(authority_repository: AuthorityRepository, records: dict[str, list[dict[str, object]]] | None = None):
    return AuthorityBackedObligationResolver(records or {})

def create_citizen_document_format_repository(*, provider_composition: ProviderComposition | None = None):
    """Select owner-scoped format persistence at the shared provider boundary."""
    composition = provider_composition or create_provider_composition()
    return create_citizen_document_format_repository_for_provider(composition=composition)
