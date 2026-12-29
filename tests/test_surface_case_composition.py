from src.platform.surface_case_composition import create_surface_case_composition


def test_surface_case_composition_uses_shared_capability_graph():
    composition = create_surface_case_composition()

    assert composition.case_capability is not None
    assert composition.evidence_capability is not None
    assert composition.authority_capability is not None
    assert composition.consent_capability is not None
    assert composition.civic_action_capability is not None
    assert composition.letter_drafting_capability is not None
    assert (
        composition.civic_action_vertical_slice._deps.letter_drafting_capability
        is composition.letter_drafting_capability
    )

    # Evidence and consent must point at the same canonical Case capability.
    assert composition.evidence_capability._cases is composition.case_capability
    assert composition.consent_capability._cases is composition.case_capability
    assert composition.civic_action_capability._case_capability is composition.case_capability


def test_atomic_consent_adapter_binds_to_each_exact_injected_repository_pair():
    from src.storage.provider_composition import ProviderComposition
    from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
    from src.storage.repositories.consent import InMemoryConsentRepository

    provider_plan = ProviderComposition.memory_first()
    cases_a = InMemoryCivicCaseRepository()
    consents_a = InMemoryConsentRepository()
    cases_b = InMemoryCivicCaseRepository()
    consents_b = InMemoryConsentRepository()

    first = create_surface_case_composition(
        provider_composition=provider_plan,
        case_repository=cases_a,
        consent_repository=consents_a,
    )
    second = create_surface_case_composition(
        provider_composition=provider_plan,
        case_repository=cases_b,
        consent_repository=consents_b,
    )

    first_atomic = first.consent_capability._atomic_repository
    second_atomic = second.consent_capability._atomic_repository
    assert first_atomic is not None
    assert second_atomic is not None
    assert first_atomic._cases is cases_a
    assert first_atomic._consents is consents_a
    assert second_atomic._cases is cases_b
    assert second_atomic._consents is consents_b
    assert second_atomic._cases is not cases_a
    assert second_atomic._consents is not consents_a
