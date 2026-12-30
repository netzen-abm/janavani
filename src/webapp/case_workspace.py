"""Citizen case-workspace routes; canonical API owns lifecycle and authorization."""
from __future__ import annotations

from uuid import uuid4

from fastapi.responses import Response
from fasthtml.common import A, Button, Div, Form, H2, H3, Input, Label, P, Select, Option, Textarea, Titled
from starlette.requests import Request

from src.webapp.services.api_client import client_for_request


def _sign_in_required():
    """Render a safe, user-facing response when no request identity is present."""
    return Titled(
        "Sign-in required",
        Div(
            H2("Sign-in required"),
            P("Your secure Janavani session is missing or expired. Sign in again before opening a case."),
            A("Return to dashboard", href="/"),
        ),
    )


def _document_preparation_pending(case_id: str):
    """Explain the verified boundary without pretending the local handoff is complete."""
    return Titled(
        "Document preparation is not ready",
        Div(
            H2("Your Case record is saved"),
            P(f"Case ID: {case_id}"),
            P(
                "The current workspace creates and reads the Case record, but the local "
                "browser draft is not yet connected to the canonical document-review flow."
            ),
            P(
                "Document preparation is paused until the browser can obtain explicit, "
                "purpose-specific consent before transmitting draft content and the review "
                "record can survive service restarts."
            ),
            P(
                "Do not enter the same private narrative again here. Your original local "
                "draft remains in the browser workspace."
            ),
            A("Return to local draft workspace", href="/"),
        ),
    )


def register_case_workspace_routes(rt) -> None:
    """Register UI routes that forward each request's verified identity assertion."""

    @rt("/cases/{case_id}/prepare")
    def get_case_workspace(case_id: str, request: Request):
        client = client_for_request(request)
        if not client.identity_assertion:
            return _sign_in_required()
        case = client.get_case(case_id)
        # Do not call the document-draft API from a metadata-only Case shell.
        # The API also fails closed until explicit preparation consent exists.
        return _document_preparation_pending(case["case_id"])

    @rt("/cases/{case_id}/review")
    def post_case_review(case_id: str, request: Request, subject: str = "", body: str = "", reason: str = ""):
        client = client_for_request(request)
        if not client.identity_assertion:
            return _sign_in_required()
        return _document_preparation_pending(case_id)

    @rt("/cases/{case_id}/consent")
    def post_case_consent(
        case_id: str, request: Request, action_id: str = "", explicit_confirmation: str = ""
    ):
        client = client_for_request(request)
        if not client.identity_assertion:
            return _sign_in_required()
        return _document_preparation_pending(case_id)

    @rt("/cases/{case_id}/artifact")
    def post_case_artifact(case_id: str, request: Request, document_format: str = "pdf"):
        client = client_for_request(request)
        if not client.identity_assertion:
            return _sign_in_required()
        return _document_preparation_pending(case_id)

    @rt("/cases/{case_id}/ready")
    def post_case_ready(case_id: str, request: Request):
        client = client_for_request(request)
        if not client.identity_assertion:
            return _sign_in_required()
        return _document_preparation_pending(case_id)
