"""Authenticated transport adapter for independent Janavani web surfaces.

The canonical API owns domain behavior. Identity is carried only as a verified,
request-scoped bearer assertion; this adapter never accepts caller-supplied actors.
"""
from __future__ import annotations

import os
from typing import Any

import httpx


class JanavaniWebAPIClient:
    """Call canonical civic endpoints without duplicating domain logic."""

    def __init__(
        self, *, base_url: str | None = None,
        identity_assertion: str | None = None, session_token: str | None = None,
    ) -> None:
        self.base_url = (base_url or os.getenv("JANAVANI_WEB_API_URL", "http://127.0.0.1:8000")).rstrip("/")
        self.identity_assertion = identity_assertion
        self.session_token = session_token

    @property
    def is_authenticated(self) -> bool:
        return bool(self.session_token or self.identity_assertion)

    def _headers(self) -> dict[str, str]:
        token = self.session_token or self.identity_assertion
        if not token:
            raise RuntimeError("Authenticated Web identity is not configured")
        return {"Authorization": f"Bearer {token}"}

    def exchange_identity_assertion(self) -> dict[str, Any]:
        """Exchange a one-use assertion for a bounded server-side session."""
        if not self.identity_assertion:
            raise RuntimeError("A trusted identity assertion is required for session exchange")
        response = httpx.post(
            self.base_url + "/identity/sessions/exchange",
            headers={"Authorization": f"Bearer {self.identity_assertion}"}, timeout=10.0,
        )
        response.raise_for_status()
        result = response.json()
        self.session_token = result.get("session_token")
        self.identity_assertion = None
        return result

    def revoke_session(self) -> bool:
        """Revoke the current server-side session."""
        if not self.session_token:
            return False
        response = httpx.post(self.base_url + "/identity/sessions/revoke",
                              headers=self._headers(), timeout=10.0)
        response.raise_for_status()
        return bool(response.json().get("revoked"))

    def _get_json(self, path: str, *, timeout: float = 20.0) -> dict[str, Any]:
        response = httpx.get(self.base_url + path, headers=self._headers(), timeout=timeout)
        response.raise_for_status()
        return response.json()

    def _post_json(
        self, path: str, payload: dict[str, Any], *, timeout: float = 20.0,
        authenticated: bool = True,
    ) -> dict[str, Any]:
        response = httpx.post(
            self.base_url + path, json=payload,
            headers=self._headers() if authenticated else {}, timeout=timeout,
        )
        response.raise_for_status()
        return response.json()

    def _download(self, path: str, payload: dict[str, Any], *, timeout: float = 30.0) -> bytes:
        response = httpx.post(
            self.base_url + path, json=payload, headers=self._headers(), timeout=timeout
        )
        response.raise_for_status()
        return response.content

    def get_local_vault_scope(self) -> dict[str, Any]:
        """Fetch the authenticated pseudonymous namespace for browser-local drafts."""
        return self._get_json("/civic/cases/local-vault/scope")

    def create_case_shell(self, *, case_type: str, expected_vault_scope: str) -> dict[str, Any]:
        """Create metadata only when the API confirms the initiating account scope."""
        return self._post_json("/civic/cases/shell", {
            "case_type": case_type, "expected_vault_scope": expected_vault_scope,
        })

    def get_case(self, case_id: str) -> dict[str, Any]:
        return self._get_json(f"/civic/cases/{case_id}")

    def prepare_document_draft(self, case_id: str) -> dict[str, Any]:
        return self._get_json(f"/civic/cases/{case_id}/document/draft")

    def prepare_structured_document_draft(
        self, case_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Use the one canonical LetterDrafting capability after Case-bound consent."""
        return self._post_json(f"/civic/cases/{case_id}/document/draft", payload, timeout=30.0)

    def preview_civic_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Request a transient preview; identity is optional unless a private format is used."""
        return self._post_json("/civic/drafts/preview", payload, timeout=45.0,
                               authenticated=self.is_authenticated)

    def record_explicit_consent(
        self, case_id: str, *, action_id: str,
        scope: str = "citizen_download_and_self_send",
    ) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/explicit-consent", {
            "scope": scope, "action_id": action_id, "explicit_confirmation": True,
        })

    def start_review(
        self, case_id: str, *, subject: str | None = None, narrative: str | None = None
    ) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/review", {
            "subject": subject, "narrative": narrative,
        })

    def review_document(
        self, case_id: str, *, document_id: str, subject: str | None = None,
        body: str | None = None, reason: str | None = None,
    ) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/document/review", {
            "document_id": document_id, "subject": subject, "body": body, "reason": reason,
        })

    def mark_ready(
        self, case_id: str, *, document_id: str, document_fingerprint: str,
        case_version: int | None, explicit_user_approval: bool,
    ) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/ready", {
            "document_id": document_id,
            "document_fingerprint": document_fingerprint,
            "case_version": case_version,
            "explicit_user_approval": explicit_user_approval,
        })

    def generate_artifact(
        self, case_id: str, *, document_id: str, document_format: str = "pdf"
    ) -> bytes:
        """Generate and immediately download an ephemeral citizen-owned artifact."""
        return self._download(f"/civic/cases/{case_id}/document/artifact", {
            "document_id": document_id, "document_format": document_format,
        })

    def add_consent(self, case_id: str, consent_id: str) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/consent", {"consent_id": consent_id})

    def add_evidence(
        self, case_id: str, evidence_id: str, *, source_channel: str = "webapp"
    ) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/evidence", {
            "evidence_id": evidence_id, "source_channel": source_channel,
        })

    def acknowledge_case(self, case_id: str, *, source_ref: str | None = None) -> dict[str, Any]:
        return self._post_json(f"/civic/cases/{case_id}/acknowledge", {
            "source_channel": "webapp", "source_ref": source_ref,
        })

    def begin_submission(self, case_id: str) -> dict[str, Any]:
        raise RuntimeError("Janavani never submits documents. Download and send it yourself.")

    def queue_submission(self, case_id: str) -> dict[str, Any]:
        raise RuntimeError("Janavani never queues document submission. Download and send it yourself.")


def client_for_request(request: object) -> JanavaniWebAPIClient:
    """Build a citizen-scoped API client from a trusted gateway assertion cookie."""
    cookies = getattr(request, "cookies", {})
    session = cookies.get("janavani_identity_session") if cookies else None
    assertion = cookies.get("janavani_identity_assertion") if cookies else None
    return JanavaniWebAPIClient(
        session_token=session, identity_assertion=assertion if not session else None,
    )
