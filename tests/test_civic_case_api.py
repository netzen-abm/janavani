import base64
import hashlib
import hmac
import json
import os
import time
from uuid import uuid4

from fastapi.testclient import TestClient

from src.web.canonical_app import app
from src.web.civic_case_dependencies import _COMPOSITION


SECRET = "test-identity-secret"
client = TestClient(app)


def setup_function() -> None:
    repository = _COMPOSITION.case_repository
    if hasattr(repository, "clear"):
        repository.clear()
    os.environ["JANAVANI_IDENTITY_ASSERTION_SECRET"] = SECRET


def _auth_header(principal_id: str = "principal-1") -> dict[str, str]:
    now = int(time.time())
    payload = {
        "iss": "janavani-identity", "aud": "janavani-api", "sub": principal_id,
        "provider": "test-identity", "subject": principal_id, "principal_id": principal_id,
        "authentication_method": "passkey", "iat": now, "exp": now + 60,
        "jti": f"test-{principal_id}-{uuid4().hex}",
        "capabilities": ["JNV-CIVIC-COMPLAINT", "case:read", "case:write", "case:review", "case:evidence", "case:consent", "case:submit", "document:review"],
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    encoded = base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
    signature = hmac.new(SECRET.encode("utf-8"), encoded.encode("ascii"), hashlib.sha256).digest()
    signed = base64.urlsafe_b64encode(signature).rstrip(b"=").decode("ascii")
    return {"Authorization": f"Bearer {encoded}.{signed}"}


def test_case_api_enforces_authenticated_ownership_and_preserves_delivery_truth() -> None:
    unauthenticated = client.post(
        "/civic/cases", json={"case_type": "corruption", "subject": "x", "narrative": "x"}
    )
    assert unauthenticated.status_code == 401

    create = client.post(
        "/civic/cases", headers=_auth_header("principal-1"),
        json={"case_id": "legacy-client-id-ignored", "case_type": "corruption",
              "subject": "Delayed public service", "narrative": "The requested service has not been delivered.",
              "created_by": "attacker-supplied-id", "jurisdiction": {"district": "Bengaluru Urban"},
              "related_organisation_id": "org-1", "related_office_id": "office-1",
              "related_official_id": "official-1", "related_representative_id": "rep-1",
              "claims": [{"claim_id": "claim-1", "statement": "Service delayed"}]},
    )
    assert create.status_code == 200
    case_id = create.json()["case_id"]
    assert case_id.startswith("case-") and case_id != "legacy-client-id-ignored"
    assert create.json()["status"] == "draft"

    assert client.get(f"/civic/cases/{case_id}", headers=_auth_header("principal-2")).status_code == 404
    missing_grant = client.post(
        f"/civic/cases/{case_id}/consent",
        headers=_auth_header(),
        json={"consent_id": "consent-not-created"},
    )
    assert missing_grant.status_code == 404
    consent = client.post(
        f"/civic/cases/{case_id}/explicit-consent",
        headers=_auth_header(),
        json={
            "scope": "citizen_download_and_self_send",
            "action_id": "case-api-preparation-consent",
            "explicit_confirmation": True,
        },
    )
    assert consent.status_code == 200, consent.json()
    # With no verified authority record selected, the citizen explicitly enters
    # the recipient. The backend labels it unverified rather than inventing one.
    draft = client.post(
        f"/civic/cases/{case_id}/document/draft",
        headers=_auth_header(),
        json={
            "template_id": "complaint.general",
            "subject": "Delayed public service",
            "issue": "The requested service has not been delivered.",
            "jurisdiction": "Bengaluru Urban",
            "recipient_name": "District Grievance Officer",
            "recipient_address": "District Office, Bengaluru Urban",
        },
    )
    assert draft.status_code == 200, draft.json()
    assert draft.json()["to"]["name"] == "District Grievance Officer"
    assert "verify before sending" in (draft.json()["to"]["role"] or "").lower()
    document_id = draft.json()["document_id"]
    reviewed = client.post(
        f"/civic/cases/{case_id}/document/review",
        headers=_auth_header(),
        json={
            "document_id": document_id,
            "subject": draft.json()["subject"],
            "body": draft.json()["body"],
            "reason": "Citizen reviewed the generated document",
        },
    )
    assert reviewed.status_code == 200, reviewed.json()
    review = client.post(
        f"/civic/cases/{case_id}/review",
        headers=_auth_header(),
        json={
            "subject": "Delayed public service",
            "narrative": "The requested service has not been delivered.",
        },
    )
    assert review.status_code == 200, review.json()
    ready = client.post(
        f"/civic/cases/{case_id}/ready",
        headers=_auth_header(),
        json={
            "document_id": document_id,
            "document_fingerprint": reviewed.json()["approval_fingerprint"],
            "case_version": review.json()["case_version"],
            "explicit_user_approval": True,
        },
    )
    assert ready.status_code == 200 and ready.json()["status"] == "ready"
    submitting = client.post(f"/civic/cases/{case_id}/submitting", headers=_auth_header(), json={})
    assert submitting.status_code == 409
    queued = client.post(f"/civic/cases/{case_id}/queued", headers=_auth_header(), json={})
    assert queued.status_code == 409
    submitted = client.post(f"/civic/cases/{case_id}/submit", headers=_auth_header(), json={})
    assert submitted.status_code == 409

    fetched = client.get(f"/civic/cases/{case_id}", headers=_auth_header())
    assert fetched.status_code == 200
    body = fetched.json()
    assert body["created_by"] == "principal-1"
    assert body["status"] == "ready"
    assert body["jurisdiction"]["district"] == "Bengaluru Urban"
    assert body["related_organisation_id"] == "org-1"
    assert body["related_official_id"] == "official-1"
    assert body["related_representative_id"] == "rep-1"
    assert body["claims"][0]["claim_id"] == "claim-1"
    assert [event["event_type"] for event in body["events"]] == [
        "created",
        "consent_recorded",
        "document_added",
        "review_started",
        "approved",
    ]
    assert body["events"][-1]["source_ref"] == (
        "document-approval:v1:" + reviewed.json()["approval_fingerprint"]
    )



def test_explicit_consent_requires_confirmation_and_uses_canonical_capability() -> None:
    created = client.post(
        "/civic/cases",
        headers=_auth_header("principal-explicit-consent"),
        json={
            "case_type": "complaint",
            "subject": "Streetlight outage",
            "narrative": "The streetlight has been out for three nights.",
        },
    )
    assert created.status_code == 200
    case_id = created.json()["case_id"]
    denied_review = client.post(
        f"/civic/cases/{case_id}/review",
        headers=_auth_header("principal-explicit-consent"),
        json={
            "subject": "Streetlight outage",
            "narrative": "The streetlight has been out for three nights.",
        },
    )
    assert denied_review.status_code == 403

    denied = client.post(
        f"/civic/cases/{case_id}/explicit-consent",
        headers=_auth_header("principal-explicit-consent"),
        json={"scope": "citizen_download_and_self_send", "action_id": "explicit-consent-denied", "explicit_confirmation": False},
    )
    assert denied.status_code == 400

    consent = client.post(
        f"/civic/cases/{case_id}/explicit-consent",
        headers=_auth_header("principal-explicit-consent"),
        json={"scope": "citizen_download_and_self_send", "action_id": "explicit-consent-accepted", "explicit_confirmation": True},
    )
    assert consent.status_code == 200, consent.json()
    assert consent.json()["consent_recorded"] is True
    assert consent.json()["status"] == "draft"
    assert consent.json()["delivery"] == "citizen_download_and_self_send"

    reviewed = client.post(
        f"/civic/cases/{case_id}/review",
        headers=_auth_header("principal-explicit-consent"),
        json={
            "subject": "Streetlight outage",
            "narrative": "The streetlight has been out for three nights.",
        },
    )
    assert reviewed.status_code == 200, reviewed.json()
    assert reviewed.json()["status"] == "review"



def test_case_shell_requires_matching_account_scope_and_never_accepts_citizen_content(monkeypatch) -> None:
    monkeypatch.setenv("JANAVANI_LOCAL_VAULT_SCOPE_SECRET", "test-local-vault-secret")
    owner_scope = client.get(
        "/civic/cases/local-vault/scope",
        headers=_auth_header("principal-shell"),
    ).json()["scope"]
    other_scope = client.get(
        "/civic/cases/local-vault/scope", headers=_auth_header("principal-other")
    ).json()["scope"]

    rejected_content = client.post(
        "/civic/cases/shell",
        headers=_auth_header("principal-shell"),
        json={
            "case_type": "complaint",
            "expected_vault_scope": owner_scope,
            "narrative": "This must never be accepted by the metadata-shell endpoint.",
        },
    )
    assert rejected_content.status_code == 422

    rejected_scope = client.post(
        "/civic/cases/shell",
        headers=_auth_header("principal-shell"),
        json={"case_type": "complaint", "expected_vault_scope": other_scope},
    )
    assert rejected_scope.status_code == 409

    created = client.post(
        "/civic/cases/shell",
        headers=_auth_header("principal-shell"),
        json={"case_type": "complaint", "expected_vault_scope": owner_scope},
    )
    assert created.status_code == 200, created.json()
    case_id = created.json()["case_id"]

    owner_view = client.get(
        f"/civic/cases/{case_id}",
        headers=_auth_header("principal-shell"),
    )
    assert owner_view.status_code == 200
    assert owner_view.json()["narrative"] == ""
    assert owner_view.json()["subject"] == "complaint"

    other_view = client.get(
        f"/civic/cases/{case_id}",
        headers=_auth_header("principal-other"),
    )
    assert other_view.status_code == 404


def test_local_vault_scope_is_authenticated_stable_and_account_scoped(monkeypatch) -> None:
    monkeypatch.setenv("JANAVANI_LOCAL_VAULT_SCOPE_SECRET", "test-local-vault-secret")
    first = client.get(
        "/civic/cases/local-vault/scope",
        headers=_auth_header("principal-vault-a"),
    )
    repeated = client.get(
        "/civic/cases/local-vault/scope",
        headers=_auth_header("principal-vault-a"),
    )
    other = client.get(
        "/civic/cases/local-vault/scope",
        headers=_auth_header("principal-vault-b"),
    )
    assert first.status_code == 200
    assert repeated.status_code == 200
    assert first.headers["cache-control"] == "no-store, private"
    assert first.headers["pragma"] == "no-cache"
    assert first.json()["scope"] == repeated.json()["scope"]
    assert first.json()["scope"] != other.json()["scope"]
    assert len(first.json()["scope"]) == 64
    assert client.get("/civic/cases/local-vault/scope").status_code == 401


def test_local_vault_scope_fails_closed_without_dedicated_secret(monkeypatch) -> None:
    monkeypatch.delenv("JANAVANI_LOCAL_VAULT_SCOPE_SECRET", raising=False)
    response = client.get(
        "/civic/cases/local-vault/scope",
        headers=_auth_header("principal-vault-a"),
    )
    assert response.status_code == 503

def test_document_approval_rejects_case_version_changed_after_review() -> None:
    from src.core.civic_case import CaseEvent, CaseEventType

    principal_id = "principal-stale-approval"
    created = client.post(
        "/civic/cases",
        headers=_auth_header(principal_id),
        json={
            "case_type": "complaint",
            "subject": "Delayed public service",
            "narrative": "The requested service has not been delivered.",
        },
    )
    assert created.status_code == 200, created.json()
    case_id = created.json()["case_id"]
    consent = client.post(
        f"/civic/cases/{case_id}/explicit-consent",
        headers=_auth_header(principal_id),
        json={
            "scope": "citizen_download_and_self_send",
            "action_id": "stale-approval-preparation",
            "explicit_confirmation": True,
        },
    )
    assert consent.status_code == 200, consent.json()
    draft = client.post(
        f"/civic/cases/{case_id}/document/draft",
        headers=_auth_header(principal_id),
        json={
            "template_id": "complaint.general",
            "subject": "Delayed public service",
            "issue": "The requested service has not been delivered.",
            "recipient_name": "District Grievance Officer",
            "recipient_address": "District Office",
        },
    )
    assert draft.status_code == 200, draft.json()
    reviewed = client.post(
        f"/civic/cases/{case_id}/document/review",
        headers=_auth_header(principal_id),
        json={
            "document_id": draft.json()["document_id"],
            "subject": draft.json()["subject"],
            "body": draft.json()["body"],
        },
    )
    assert reviewed.status_code == 200, reviewed.json()
    started = client.post(
        f"/civic/cases/{case_id}/review",
        headers=_auth_header(principal_id),
        json={"subject": draft.json()["subject"], "narrative": draft.json()["body"]},
    )
    assert started.status_code == 200, started.json()

    repository = _COMPOSITION.case_repository
    current = repository.get(case_id, principal_id=principal_id)
    assert current is not None
    current.events.append(CaseEvent(
        event_id="event-concurrent-case-change",
        case_id=case_id,
        event_type=CaseEventType.EDITED,
        occurred_at="2027-01-01T00:00:00Z",
        actor_id=principal_id,
    ))
    repository.save(current, principal_id=principal_id)

    stale_approval = client.post(
        f"/civic/cases/{case_id}/ready",
        headers=_auth_header(principal_id),
        json={
            "document_id": draft.json()["document_id"],
            "document_fingerprint": reviewed.json()["approval_fingerprint"],
            "case_version": started.json()["case_version"],
            "explicit_user_approval": True,
        },
    )
    assert stale_approval.status_code == 409, stale_approval.json()
    assert "case approval is stale" in stale_approval.json()["detail"].lower()
    latest = repository.get(case_id, principal_id=principal_id)
    assert latest is not None and latest.status.value == "review"

