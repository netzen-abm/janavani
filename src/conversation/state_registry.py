"""Canonical Telegram conversation state registry.

This module owns only state-to-handler routing. Workflow steps own their
individual interaction responsibilities; shared civic capabilities own domain
semantics.
"""
from __future__ import annotations

from conversation.constants import (
    WAITING_FOR_ADDRESS,
    WAITING_FOR_CONSENT,
    WAITING_FOR_DISTRICT,
    WAITING_FOR_FORMAT,
    WAITING_FOR_GENERATE,
    WAITING_FOR_IDENTITY,
    WAITING_FOR_ISSUE,
    WAITING_FOR_NAME,
    WAITING_FOR_OFFICE,
    WAITING_FOR_OFFICE_FALLBACK,
    WAITING_FOR_OFFICE_MANUAL,
    WAITING_FOR_OFFICE_SELECTION,
    WAITING_FOR_PREVIEW,
    WAITING_FOR_DOCUMENT,
    WAITING_FOR_CIVIC_DRAFT_TYPE,
    WAITING_FOR_CIVIC_DRAFT_ISSUE,
    WAITING_FOR_CIVIC_DRAFT_JURISDICTION,
    WAITING_FOR_CIVIC_DRAFT_CONDITIONS,
    WAITING_FOR_CIVIC_DRAFT_RECORDS,
    WAITING_FOR_CIVIC_DRAFT_EXISTING,
    WAITING_FOR_CIVIC_DRAFT_CHOICE,
)
from conversation.steps.address import handle_address
from conversation.steps.consent import handle_consent
from conversation.steps.district import handle_district
from conversation.steps.document import handle_document
from conversation.steps.format import handle_format
from conversation.steps.generate import handle_generate
from conversation.steps.identity import handle_identity
from conversation.steps.issue import handle_issue
from conversation.steps.name import handle_name
from conversation.steps.office_fallback import handle_office_fallback
from conversation.steps.office_manual import handle_office_manual
from conversation.steps.office_selection import handle_office_selection
from conversation.steps.preview import handle_preview
from conversation.steps.select_office import handle_select_office
from conversation.steps.civic_draft import handle_civic_draft_text

STATE_HANDLERS = {
    WAITING_FOR_ISSUE: handle_issue,
    WAITING_FOR_DOCUMENT: handle_document,
    WAITING_FOR_DISTRICT: handle_district,
    WAITING_FOR_OFFICE: handle_select_office,
    WAITING_FOR_OFFICE_SELECTION: handle_office_selection,
    WAITING_FOR_OFFICE_MANUAL: handle_office_manual,
    WAITING_FOR_OFFICE_FALLBACK: handle_office_fallback,
    WAITING_FOR_PREVIEW: handle_preview,
    WAITING_FOR_IDENTITY: handle_identity,
    WAITING_FOR_NAME: handle_name,
    WAITING_FOR_ADDRESS: handle_address,
    WAITING_FOR_FORMAT: handle_format,
    WAITING_FOR_CONSENT: handle_consent,
    WAITING_FOR_GENERATE: handle_generate,
    WAITING_FOR_CIVIC_DRAFT_TYPE: handle_civic_draft_text,
    WAITING_FOR_CIVIC_DRAFT_ISSUE: handle_civic_draft_text,
    WAITING_FOR_CIVIC_DRAFT_JURISDICTION: handle_civic_draft_text,
    WAITING_FOR_CIVIC_DRAFT_CONDITIONS: handle_civic_draft_text,
    WAITING_FOR_CIVIC_DRAFT_RECORDS: handle_civic_draft_text,
    WAITING_FOR_CIVIC_DRAFT_EXISTING: handle_civic_draft_text,
    WAITING_FOR_CIVIC_DRAFT_CHOICE: handle_civic_draft_text,
}

def get_handler(state: str):
    return STATE_HANDLERS.get(state)
