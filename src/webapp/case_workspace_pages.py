"""Presentational components for the citizen Case workspace."""
from __future__ import annotations

from fasthtml.common import (
    A, Button, Div, Form, H1, H2, Input, Label, P, Script, Textarea, Titled,
)


def page(title: str, *children):
    return Titled("JanaVani — " + title, Div(*children, cls="container"))


def notice(title: str, message: str, *, case_id: str | None = None):
    content = [H2(title), P(message)]
    if case_id:
        content.append(P("Case ID: " + case_id))
    content.append(A("Return to local draft workspace", href="/"))
    return page(title, Div(*content, cls="card"))


def preparation(case_id: str, draft_id: str, case_type: str, template_id: str):
    return page("Prepare your document",
        Div(H1("Step 1 — Prepare a document"),
            P("Your saved draft is loaded from this browser. Review it and add the recipient details."),
            P("Nothing is sent for drafting until you confirm temporary server processing."),
            P(
                "After consent, the subject and matter are processed temporarily by JanaVani. "
                "A short-lived review copy is held in service memory and may be lost on expiry "
                "or restart. Your original draft remains in this browser. "
                "IndexedDB is not encrypted by JanaVani."
            ),
            cls="card"),
        Form(id="case-preparation-form", action=f"/cases/{case_id}/consent", method="post",
             cls="card", data_case_id=case_id, data_case_type=case_type)(
            Input(type="hidden", name="local_draft_id", value=draft_id),
            Input(type="hidden", name="action_id", id="preparation-action-id"),
            Input(type="hidden", name="template_id", id="preparation-template-id", value=template_id),
            Input(type="hidden", id="preparation-case-id", value=case_id),
            Input(type="hidden", id="preparation-case-type", value=case_type),
            Label("Document subject"),
            Input(name="subject", id="preparation-subject", required=True, maxlength="500"),
            Label("Describe the matter"),
            Textarea(name="issue", id="preparation-issue", rows="8", required=True, maxlength="20000"),
            Label("Additional proposal or notice (optional)"),
            Textarea(name="proposal_or_notice", rows="4", maxlength="12000"),
            Label("Existing records requested (required for RTI)"),
            Textarea(name="requested_documents", id="requested-documents", rows="4"),
            Label("Jurisdiction / public authority (required for RTI)"),
            Input(name="jurisdiction", id="preparation-jurisdiction", maxlength="500"),
            Label("Legal or policy provisions (one per line; optional)"),
            Textarea(name="legal_framework", rows="3"),
            Label("Proposed contract terms / requested conditions (required for contract drafts)"),
            Textarea(name="requested_conditions", id="requested-conditions", rows="3"),
            Label("Response period (optional)"),
            Input(name="response_period", maxlength="120"),
            Label("Recipient / office name"),
            Input(name="recipient_name", id="recipient-name", required=True, maxlength="240"),
            Label("Recipient postal address"),
            Textarea(name="recipient_address", id="recipient-address", required=True, rows="4", maxlength="2000"),
            Label("Recipient email (optional)"),
            Input(name="recipient_email", type="email", maxlength="320"),
            P(id="preparation-local-status", role="status"),
            Button("Save changes in this browser", type="button", id="save-preparation-local"),
            Label(Input(type="checkbox", name="explicit_confirmation", value="yes", required=True),
                  " I consent to temporary server processing of this draft for document preparation."),
            Button("Prepare document", type="submit", cls="button-primary"),
        ),
        Script(src="/assets/janavani-case-preparation"),
    )


def review(case_id: str, draft: dict):
    recipient = draft.get("to") or {}
    return page("Review your draft",
        Div(H1("Step 2 — Review your document"),
            P("Check the entire draft and correct anything that is inaccurate."),
            P("To: " + recipient.get("name", "")), P(recipient.get("address", "")), cls="card"),
        Form(action=f"/cases/{case_id}/review", method="post", cls="card")(
            Input(type="hidden", name="document_id", value=draft["document_id"]),
            Label("Document subject"),
            Input(name="subject", value=draft.get("subject", ""), required=True, maxlength="500"),
            Label("Document text"),
            Textarea(name="body", rows="18", required=True)(draft.get("body", "")),
            Label("Reason for edits (optional)"),
            Input(name="reason", maxlength="240"),
            Button("Save review and continue", type="submit", cls="button-primary"),
        ),
    )


def approval(case_id: str, draft: dict):
    recipient = draft.get("to") or {}
    return page("Approve your document",
        Div(H1("Step 3 — Final approval"),
            P("Review the recipient, facts, dates, references and legal wording."),
            P("Your approval only authorises JanaVani to generate a file for you to download. It does not submit or send the document."),
            cls="card"),
        Div(H2(draft.get("subject", "")), P("Recipient: " + recipient.get("name", "")),
            P(recipient.get("address", "")),
            Textarea(rows="18", disabled=True)(draft.get("body", "")), cls="card"),
        Form(action=f"/cases/{case_id}/ready", method="post", cls="card")(
            Input(type="hidden", name="document_id", value=draft["document_id"]),
            Input(type="hidden", name="document_fingerprint", value=draft["approval_fingerprint"]),
            Input(type="hidden", name="case_version", value=draft["case_version"]),
            Label(Input(type="checkbox", name="explicit_approval", value="yes", required=True),
                  " I have reviewed this document and approve generating a download."),
            Button("Approve document", type="submit", cls="button-primary"),
        ),
    )


def download(case_id: str, document_id: str):
    return page("Download your document",
        Div(H1("Your document is ready"),
            P("Choose PDF or Word format. JanaVani generates the file for download only."),
            P("You remain responsible for checking the document and sending it yourself."),
            cls="card"),
        Form(action=f"/cases/{case_id}/artifact", method="post", cls="card")(
            Input(type="hidden", name="document_id", value=document_id),
            Button("Download PDF", name="document_format", value="pdf", type="submit", cls="button-primary"),
            Button("Download Word document", name="document_format", value="docx", type="submit"),
        ),
        A("Return to local draft workspace", href="/"),
    )
