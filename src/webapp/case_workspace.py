"""Authenticated WebApp handlers for the shared citizen Case document workflow."""
from __future__ import annotations

import re

from fastapi.responses import Response
from starlette.requests import Request

from src.webapp.case_workspace_pages import approval, download, notice, preparation, review
from src.webapp.services.api_client import client_for_request

_LOCAL_ID = re.compile(r"local-[a-zA-Z0-9-]{8,80}")
_PREPARATION_SCOPE = "server_processing_for_document_preparation"
_TEMPLATES = {
    "complaint": "complaint.general", "corruption": "complaint.general",
    "misbehaviour": "complaint.general", "transfer_concern": "complaint.general",
    "grievance": "grievance.service", "rti": "rti.records",
    "petition": "petition.general", "appeal": "petition.general",
    "representation": "representation.general", "objection": "representation.general",
    "non_consent": "representation.general", "other": "contract.general",
}


def _authenticated(client) -> bool:
    return bool(getattr(client, "session_token", None) or getattr(client, "identity_assertion", None))


def _lines(value: str) -> tuple[str, ...]:
    return tuple(line.strip() for line in value.splitlines() if line.strip())


def register_case_workspace_routes(rt) -> None:
    """Register UI routes; authentication and domain decisions remain in the API."""

    @rt("/cases/{case_id}/prepare")
    def get_case_workspace(case_id: str, request: Request, draft_id: str = ""):
        client = client_for_request(request)
        if not _authenticated(client):
            return notice("Sign-in required", "Sign in again before preparing a document.")
        if not _LOCAL_ID.fullmatch(draft_id):
            return notice("Open a saved draft", "Return to the browser workspace and choose a saved Case draft.")
        try:
            case = client.get_case(case_id)
            case_type = case.get("case_type", "complaint")
            template_id = _TEMPLATES.get(case_type)
            if not template_id:
                return notice("Draft type unavailable", "Choose a supported civic action type.")
            return preparation(case_id, draft_id, case_type, template_id)
        except Exception:
            return notice("Case unavailable", "This Case could not be opened. Your local draft remains in this browser.")

    @rt("/cases/{case_id}/consent")
    def post_case_consent(
        case_id: str, request: Request, local_draft_id: str = "", action_id: str = "",
        explicit_confirmation: str = "", template_id: str = "", subject: str = "",
        issue: str = "", proposal_or_notice: str = "", requested_documents: str = "",
        jurisdiction: str = "", legal_framework: str = "", requested_conditions: str = "",
        response_period: str = "", recipient_name: str = "", recipient_address: str = "",
        recipient_email: str = "",
    ):
        client = client_for_request(request)
        if not _authenticated(client):
            return notice("Sign-in required", "Sign in again. Your local draft has not been deleted.")
        if not _LOCAL_ID.fullmatch(local_draft_id) or explicit_confirmation != "yes":
            return notice("Consent required", "No document was prepared. Explicitly confirm temporary server processing first.")
        try:
            case = client.get_case(case_id)
            expected = _TEMPLATES.get(case.get("case_type", ""))
            if not expected or template_id != expected:
                raise ValueError("The selected template does not match this Case type.")
            if not action_id.strip() or len(action_id) > 200:
                raise ValueError("A valid preparation confirmation is required.")
            if not all(value.strip() for value in (subject, issue, recipient_name, recipient_address)):
                raise ValueError("Subject, matter, recipient name and postal address are required.")
            case_type = case.get("case_type", "")
            if case_type == "rti" and (
                not _lines(requested_documents) or not jurisdiction.strip()
            ):
                return notice(
                    "RTI details required",
                    "Add the public authority's jurisdiction and list the records you are requesting before continuing.",
                    case_id=case_id,
                )
            if case_type == "other" and (
                not _lines(requested_conditions) or not jurisdiction.strip()
            ):
                return notice(
                    "Contract details required",
                    "Add the relevant jurisdiction and the contract terms or conditions you want drafted before continuing.",
                    case_id=case_id,
                )
            client.record_explicit_consent(case_id, action_id=action_id, scope=_PREPARATION_SCOPE)
            payload = {
                "template_id": expected, "subject": subject, "issue": issue,
                "proposal_or_notice": proposal_or_notice,
                "requested_documents": _lines(requested_documents),
                "jurisdiction": jurisdiction or None, "legal_framework": _lines(legal_framework),
                "requested_conditions": _lines(requested_conditions),
                "response_period": response_period or None,
                "recipient_name": recipient_name, "recipient_address": recipient_address,
                "recipient_email": recipient_email or None,
            }
            draft = client.prepare_structured_document_draft(case_id, payload)
            return review(case_id, draft)
        except Exception:
            return notice(
                "Document preparation failed",
                "No document was prepared. Your original remains in this browser. "
                "Check the recipient, jurisdiction and request fields, then try again.",
                case_id=case_id,
            )

    @rt("/cases/{case_id}/review")
    def post_case_review(
        case_id: str, request: Request, document_id: str = "", subject: str = "",
        body: str = "", reason: str = "",
    ):
        client = client_for_request(request)
        if not _authenticated(client):
            return notice("Sign-in required", "Sign in again before reviewing this document.")
        try:
            draft = client.review_document(
                case_id, document_id=document_id, subject=subject, body=body, reason=reason
            )
            draft["case_version"] = client.start_review(case_id, subject=subject, narrative=body)["case_version"]
            return approval(case_id, draft)
        except Exception:
            return notice("Review copy unavailable", "The temporary review copy may have expired or the service may have restarted. Your original local draft remains unchanged.", case_id=case_id)

    @rt("/cases/{case_id}/ready")
    def post_case_ready(case_id: str, request: Request, document_id: str = "",
                        document_fingerprint: str = "", case_version: int | None = None,
                        explicit_approval: str = ""):
        client = client_for_request(request)
        if not _authenticated(client):
            return notice("Sign-in required", "Sign in again before approving this document.")
        if explicit_approval != "yes":
            return notice("Approval required", "No download was generated because explicit approval was not provided.", case_id=case_id)
        try:
            if not document_id or not re.fullmatch(r"[a-f0-9]{64}", document_fingerprint):
                return notice(
                    "Approval expired",
                    "The reviewed document changed. Return to review and approve the current version.",
                    case_id=case_id,
                )
            client.mark_ready(
                case_id,
                document_id=document_id,
                document_fingerprint=document_fingerprint,
                case_version=case_version,
                explicit_user_approval=True,
            )
            return download(case_id, document_id)
        except Exception:
            return notice("Approval could not be recorded", "The review copy may have expired. Reopen your local draft and prepare it again.", case_id=case_id)

    @rt("/cases/{case_id}/artifact")
    def post_case_artifact(
        case_id: str, request: Request, document_id: str = "", document_format: str = "pdf"
    ):
        client = client_for_request(request)
        if not _authenticated(client):
            return notice("Sign-in required", "Sign in again before downloading.")
        if document_format not in {"pdf", "docx"}:
            return notice("Unsupported format", "Choose PDF or Word document.")
        try:
            payload = client.generate_artifact(
                case_id, document_id=document_id, document_format=document_format
            )
            media = "application/pdf" if document_format == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            return Response(
                content=payload, media_type=media,
                headers={
                    "Content-Disposition": f'attachment; filename="janavani-document.{document_format}"',
                    "Cache-Control": "no-store, private",
                    "X-Janavani-Delivery": "citizen-download-only",
                },
            )
        except Exception:
            return notice("Download unavailable", "Your temporary review copy may have expired. Your local draft remains in this browser.", case_id=case_id)
