"""Stable public contract for canonical citizen consent operations."""
from __future__ import annotations

from dataclasses import dataclass

from src.capabilities.civic_case import CivicCaseResult
from src.core.consent import Consent

CAPABILITY_ID = "case:consent"
PURPOSE_SUBMISSION = "case_submission"
PURPOSE_DOCUMENT_PREPARATION = "document_preparation"


@dataclass(frozen=True)
class ConsentResult:
    """Canonical consent record plus the resulting owned Case projection."""

    consent: Consent
    case: CivicCaseResult
