import base64
import hashlib
import hmac
import json
import os
import time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.core.authority import AuthorityContact, AuthorityRecord
from src.core.evidence import EvidenceObject, EvidenceSource
from src.platform.composition import create_civic_action_vertical_slice
from src.storage.repositories.authority import InMemoryAuthorityRepository
from src.storage.repositories.civic_case import InMemoryCivicCaseRepository
from src.storage.repositories.consent import InMemoryConsentRepository
from src.storage.repositories.document_artifact import InMemoryDocumentArtifactRepository
from src.storage.repositories.document_review import InMemoryDocumentReviewRepository
from src.storage.repositories.evidence import InMemoryEvidenceRepository
from src.web import civic_case_router, civic_case_dependencies, civic_case_lifecycle_router, civic_case_document_router
from src.web.canonical_app import app


SECRET = "test-identity-secret"
client = TestClient(app)


def _auth_header(principal_id: str = "principal-1") -> dict[str, str]:
    now = int(time.time())
    payload = {
        "iss": "janavani-identity", "aud": "janavani-api", "sub": principal_id,
        "provider": "test-identity", "subject": principal_id, "principal_id": principal_id,
        "authentication_method": "passkey", "iat": now, "exp": now + 60,
        "jti": f"web-e2e-{principal_id}-{uuid4().hex}",
        "capabilities": [
            "JNV-CIVIC-COMPLAINT", "case:read", "case:write", "case:review",
            "case:evidence", "case:consent", "evidence:register", "evidence:read",
            "document:review",
        ],
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    encoded = base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
    signature = hmac.new(SECRET.encode("utf-8"), encoded.encode("ascii"), hashlib.sha256).digest()
    signed = base64.urlsafe_b64encode(signature).rstrip(b"=").decode("ascii")
    return {"Authorization": f"Bearer {encoded}.{signed}"}


def _grant_preparation_consent(
    case_id: str, *, principal_id: str = "principal-1",
    action_id: str | None = None, scope: str = "server_processing_for_document_preparation"
):
    response = client.post(
        f"/civic/cases/{case_id}/explicit-consent",
        headers=_auth_header(principal_id),
        json={
            "action_id": action_id or f"prepare-{case_id}",
            "scope": scope,
            "explicit_confirmation": True,
        },
    )
    assert response.status_code == 200, response.json()
    return response


@pytest.fixture()
def web_state(monkeypatch):
    cases = InMemoryCivicCaseRepository()
    authorities = InMemoryAuthorityRepository([
        AuthorityRecord(
            authority_id="office-e2e",
            name="District Officer",
            authority_type="district",
            jurisdiction={"city": "Bengaluru"},
            primary_contact=AuthorityContact(
                name="District Officer", address="District Office", email="office@example.test", role="District Officer"
            ),
            verification_status="VERIFIED",
        )
    ])
    evidence = InMemoryEvidenceRepository()
    consents = InMemoryConsentRepository()
    reviews = InMemoryDocumentReviewRepository()
    artifacts = InMemoryDocumentArtifactRepository()
    composition = civic_case_router.create_web_civic_action_composition(
        case_repository=cases,
        authority_repository=authorities,
        evidence_repository=evidence,
        consent_repository=consents,
        document_review_repository=reviews,
        artifact_repository=artifacts,
    )
    monkeypatch.setattr(civic_case_router, "_REPOSITORY", cases)
    monkeypatch.setattr(civic_case_router, "_EVIDENCE_REPOSITORY", evidence)
    monkeypatch.setattr(civic_case_router, "_COMPOSITION", composition)
    monkeypatch.setattr(civic_case_router, "_CAPABILITY", composition.case_capability)
    monkeypatch.setattr(civic_case_router, "_CIVIC_ACTION", composition.civic_action)
    monkeypatch.setattr(civic_case_router, "CONSENT", composition.consent_capability)
    monkeypatch.setattr(civic_case_dependencies, "_COMPOSITION", composition)
    monkeypatch.setattr(civic_case_dependencies, "CAPABILITY", composition.case_capability)
    monkeypatch.setattr(civic_case_dependencies, "CIVIC_ACTION", composition.civic_action)
    monkeypatch.setattr(civic_case_lifecycle_router, "CAPABILITY", composition.case_capability)
    monkeypatch.setattr(civic_case_lifecycle_router, "_CIVIC_ACTION", composition.civic_action)
    monkeypatch.setattr(civic_case_lifecycle_router, "CONSENT", composition.consent_capability)
    monkeypatch.setattr(civic_case_lifecycle_router, "DOCUMENT_REVIEW", composition.document_review_capability)
    monkeypatch.setattr(civic_case_document_router, "CIVIC_ACTION", composition.civic_action)
    monkeypatch.setattr(civic_case_document_router, "CAPABILITY", composition.case_capability)
    monkeypatch.setattr(civic_case_document_router, "CONSENT", composition.consent_capability)
    monkeypatch.setattr(civic_case_document_router, "DOCUMENT_REVIEW", composition.document_review_capability)
    os.environ["JANAVANI_IDENTITY_ASSERTION_SECRET"] = SECRET
    return cases, evidence, consents, reviews, artifacts


def test_web_completes_case_evidence_consent_document_review_and_artifact(web_state):
    cases, evidence, consents, reviews, artifacts = web_state
    created = client.post(
        "/civic/cases", headers=_auth_header(),
        json={
            "case_type": "complaint",
            "subject": "Unsafe road condition",
            "narrative": "The road requires urgent repair.",
            "related_office_id": "office-e2e",
        },
    )
    assert created.status_code == 200
    case_id = created.json()["case_id"]

    evidence.save(EvidenceObject(
        evidence_id="evidence-e2e",
        evidence_type="photo",
        storage_ref="local://e2e-photo",
        sha256="a" * 64,
        received_at="2026-09-09T10:00:00Z",
        provenance=(EvidenceSource(source_id="capture-e2e", source_type="citizen"),),
    ))
    attached = client.post(
        f"/civic/cases/{case_id}/evidence", headers=_auth_header(),
        json={"evidence_id": "evidence-e2e", "source_channel": "webapp"},
    )
    assert attached.status_code == 200
    assert attached.json()["event"] == "evidence_added"

    consent = _grant_preparation_consent(
        case_id,
        action_id="web-e2e-preparation-consent-1",
        scope="office:office-e2e",
    )
    assert consent.json()["consent_recorded"] is True
    assert consent.json()["scope"] == "office:office-e2e"
    grants = consents.list_for_subject("principal-1")
    assert len(grants) == 1
    assert grants[0].purpose == "document_preparation"
    assert grants[0].scope == ("office:office-e2e",)
    consent_case = cases.get(case_id)
    assert consent_case is not None
    assert grants[0].consent_id in consent_case.consent_refs
    assert sum(
        event.event_id == f"consent-{grants[0].consent_id}"
        for event in consent_case.events
    ) == 1

    draft = client.get(f"/civic/cases/{case_id}/document/draft", headers=_auth_header())
    assert draft.status_code == 200
    document_id = draft.json()["document_id"]
    assert draft.json()["to"]["name"] == "District Officer"
    assert draft.json()["template_id"] == "complaint.general"
    assert draft.json()["template_version"] == 1
    assert "not legal advice" in draft.json()["body"].lower()

    reviewed = client.post(
        f"/civic/cases/{case_id}/document/review", headers=_auth_header(),
        json={"document_id": document_id, "body": "Corrected citizen narrative.", "reason": "Citizen correction"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["body"] == "Corrected citizen narrative."
    assert reviews.get(document_id).body == "Corrected citizen narrative."

    started = client.post(f"/civic/cases/{case_id}/review", headers=_auth_header(), json={"subject": "Unsafe road condition", "narrative": "The road requires urgent repair."})
    assert started.status_code == 200, started.json()
    ready = client.post(
        f"/civic/cases/{case_id}/ready", headers=_auth_header(),
        json={
            "document_id": document_id,
            "document_fingerprint": reviewed.json()["approval_fingerprint"],
            "case_version": started.json()["case_version"],
            "explicit_user_approval": True,
        },
    )
    assert ready.status_code == 200 and ready.json()["status"] == "ready"
    approved_case = cases.get(case_id)
    assert approved_case.events[-1].source_ref == (
        "document-approval:v1:" + reviewed.json()["approval_fingerprint"]
    )

    artifact = client.post(
        f"/civic/cases/{case_id}/document/artifact", headers=_auth_header(),
        json={"document_id": document_id, "document_format": "pdf"},
    )
    assert artifact.status_code == 200
    assert artifact.headers["X-Janavani-Delivery"] == "citizen-download-only"
    assert artifact.headers["Cache-Control"] == "no-store, private"
    assert artifact.headers["Content-Type"].startswith("application/pdf")
    assert artifact.content.startswith(b"%PDF")
    assert artifact.headers["X-Artifact-SHA256"]

    # An edit after approval invalidates the previous approval before any download.
    changed = client.post(
        f"/civic/cases/{case_id}/document/review", headers=_auth_header(),
        json={"document_id": document_id, "body": "A materially changed version."},
    )
    assert changed.status_code == 200
    stale_artifact = client.post(
        f"/civic/cases/{case_id}/document/artifact", headers=_auth_header(),
        json={"document_id": document_id, "document_format": "pdf"},
    )
    assert stale_artifact.status_code == 409
    assert "changed after approval" in stale_artifact.json()["detail"].lower()

    # A fresh review followed by a fresh explicit approval restores download access.
    re_review = client.post(
        f"/civic/cases/{case_id}/review", headers=_auth_header(),
        json={"subject": "Unsafe road condition", "narrative": "A materially changed version."},
    )
    assert re_review.status_code == 200
    re_approval = client.post(
        f"/civic/cases/{case_id}/ready", headers=_auth_header(),
        json={
            "document_id": document_id,
            "document_fingerprint": changed.json()["approval_fingerprint"],
            "case_version": re_review.json()["case_version"],
            "explicit_user_approval": True,
        },
    )
    assert re_approval.status_code == 200
    refreshed_artifact = client.post(
        f"/civic/cases/{case_id}/document/artifact", headers=_auth_header(),
        json={"document_id": document_id, "document_format": "pdf"},
    )
    assert refreshed_artifact.status_code == 200

    evidence.save(EvidenceObject(
        evidence_id="evidence-after-document-approval",
        evidence_type="photo",
        storage_ref="local://later-evidence",
        sha256="b" * 64,
        received_at="2026-12-31T00:00:00Z",
        provenance=(EvidenceSource(source_id="later-capture", source_type="citizen"),),
    ))
    attached_later = client.post(
        f"/civic/cases/{case_id}/evidence", headers=_auth_header(),
        json={"evidence_id": "evidence-after-document-approval", "source_channel": "webapp"},
    )
    assert attached_later.status_code == 200
    evidence_stale_artifact = client.post(
        f"/civic/cases/{case_id}/document/artifact", headers=_auth_header(),
        json={"document_id": document_id, "document_format": "pdf"},
    )
    assert evidence_stale_artifact.status_code == 409

    # The primary WebApp path must not create a durable artifact reference.
    assert artifacts.list_for_case(case_id) == []

    final_case = client.get(f"/civic/cases/{case_id}", headers=_auth_header())
    assert final_case.status_code == 200
    body = final_case.json()
    assert body["status"] == "ready"
    assert "evidence-e2e" in body["evidence_refs"]
    assert document_id in body["document_refs"]

    direct_submit = client.post(f"/civic/cases/{case_id}/submit", headers=_auth_header(), json={})
    assert direct_submit.status_code == 409


def test_web_rti_drafting_requires_records_and_uses_shared_template(web_state):
    created = client.post(
        "/civic/cases",
        headers=_auth_header(),
        json={
            "case_type": "rti",
            "subject": "Road maintenance records",
            "narrative": "I seek existing records about the road maintenance work.",
            "jurisdiction": {"district": "Bengaluru Urban", "state": "Karnataka"},
            "related_office_id": "office-e2e",
        },
    )
    assert created.status_code == 200, created.json()
    case_id = created.json()["case_id"]
    _grant_preparation_consent(case_id)

    incomplete = client.post(
        f"/civic/cases/{case_id}/document/draft",
        headers=_auth_header(),
        json={
            "template_id": "rti.records",
            "subject": "Road maintenance records",
            "issue": "I seek existing records about the road maintenance work.",
            "jurisdiction": "Bengaluru Urban, Karnataka",
        },
    )
    assert incomplete.status_code == 422
    assert "requested_documents" in incomplete.json()["detail"]

    prepared = client.post(
        f"/civic/cases/{case_id}/document/draft",
        headers=_auth_header(),
        json={
            "template_id": "rti.records",
            "subject": "Road maintenance records",
            "issue": "I seek existing records about the road maintenance work.",
            "requested_documents": (
                "Copies of the work order and completion certificate",
                "Measurement book entries for the relevant road work",
            ),
            "jurisdiction": "Bengaluru Urban, Karnataka",
        },
    )
    assert prepared.status_code == 200, prepared.json()
    assert prepared.json()["template_id"] == "rti.records"
    assert prepared.json()["template_version"] == 1
    assert "Existing records requested" in prepared.json()["body"]
    assert "completion certificate" in prepared.json()["body"]


def test_web_contract_draft_uses_same_civic_drafting_capability(web_state):
    created = client.post(
        "/civic/cases",
        headers=_auth_header(),
        json={
            "case_type": "other",
            "subject": "Service agreement",
            "narrative": "The parties want a written agreement for the proposed service.",
            "jurisdiction": {"city": "Bengaluru", "state": "Karnataka"},
            "related_office_id": "office-e2e",
        },
    )
    assert created.status_code == 200, created.json()
    case_id = created.json()["case_id"]
    _grant_preparation_consent(case_id)

    prepared = client.post(
        f"/civic/cases/{case_id}/document/draft",
        headers=_auth_header(),
        json={
            "template_id": "contract.general",
            "subject": "Service agreement",
            "issue": "The parties want a written agreement for the proposed service.",
            "requested_conditions": (
                "Define the services and deliverables",
                "Set out payment timing and acceptance criteria",
            ),
            "jurisdiction": "Bengaluru, Karnataka",
        },
    )
    assert prepared.status_code == 200, prepared.json()
    assert prepared.json()["template_id"] == "contract.general"
    assert prepared.json()["template_version"] == 1
    assert "legal review required" in prepared.json()["document_type"].lower()
    assert "qualified legal review before signing" in prepared.json()["body"].lower()
    assert prepared.json()["submission"] == "not_submitted"



def test_document_draft_endpoints_fail_closed_without_case_bound_preparation_consent(web_state):
    cases, _, _, reviews, _ = web_state
    created = client.post(
        "/civic/cases",
        headers=_auth_header(),
        json={
            "case_type": "complaint",
            "subject": "Drainage blockage",
            "narrative": "A public drain is blocked and overflowing.",
            "related_office_id": "office-e2e",
        },
    )
    assert created.status_code == 200, created.json()
    case_id = created.json()["case_id"]

    get_draft = client.get(
        f"/civic/cases/{case_id}/document/draft", headers=_auth_header()
    )
    assert get_draft.status_code == 403
    assert "consent" in get_draft.json()["detail"].lower()

    create_draft = client.post(
        f"/civic/cases/{case_id}/document/draft",
        headers=_auth_header(),
        json={
            "template_id": "complaint.general",
            "subject": "Drainage blockage",
            "issue": "A public drain is blocked and overflowing.",
        },
    )
    assert create_draft.status_code == 403

    review_without_consent = client.post(
        f"/civic/cases/{case_id}/document/review",
        headers=_auth_header(),
        json={
            "document_id": "doc-not-created",
            "body": "This edit must not run before consent.",
        },
    )
    assert review_without_consent.status_code == 403

    artifact_without_consent = client.post(
        f"/civic/cases/{case_id}/document/artifact",
        headers=_auth_header(),
        json={"document_id": "doc-not-created", "document_format": "pdf"},
    )
    assert artifact_without_consent.status_code == 403

    assert reviews.get("doc-not-created") is None
    assert cases.get(case_id).document_refs == []


def test_document_review_and_artifact_are_bound_to_the_route_case(web_state):
    _, _, _, reviews, _ = web_state
    first = client.post(
        "/civic/cases", headers=_auth_header(),
        json={
            "case_type": "complaint", "subject": "Road damage",
            "narrative": "A road is damaged.", "related_office_id": "office-e2e",
        },
    )
    second = client.post(
        "/civic/cases", headers=_auth_header(),
        json={
            "case_type": "complaint", "subject": "Water outage",
            "narrative": "Water supply stopped.", "related_office_id": "office-e2e",
        },
    )
    assert first.status_code == 200 and second.status_code == 200
    first_id, second_id = first.json()["case_id"], second.json()["case_id"]
    _grant_preparation_consent(first_id)
    _grant_preparation_consent(second_id)

    draft = client.get(
        f"/civic/cases/{first_id}/document/draft", headers=_auth_header()
    )
    assert draft.status_code == 200, draft.json()
    document_id = draft.json()["document_id"]
    assert reviews.get(document_id) is not None

    cross_case_review = client.post(
        f"/civic/cases/{second_id}/document/review",
        headers=_auth_header(),
        json={"document_id": document_id, "body": "Attempted cross-case edit."},
    )
    assert cross_case_review.status_code == 404

    cross_case_artifact = client.post(
        f"/civic/cases/{second_id}/document/artifact",
        headers=_auth_header(),
        json={"document_id": document_id, "document_format": "pdf"},
    )
    assert cross_case_artifact.status_code == 404

def test_retired_document_package_endpoint_returns_410_without_body():
    response = client.post(
        "/civic/cases/case-retired/document/package",
        headers=_auth_header(),
    )
    assert response.status_code == 410
    assert "retired" in response.json()["detail"].lower()


def test_case_review_and_readiness_fail_closed_without_document_preparation_consent(web_state):
    cases, _, _, _, _ = web_state
    created = client.post(
        "/civic/cases", headers=_auth_header(),
        json={
            "case_type": "complaint",
            "subject": "Consent boundary",
            "narrative": "The case must not be processed before preparation consent.",
            "related_office_id": "office-e2e",
        },
    )
    assert created.status_code == 200
    case_id = created.json()["case_id"]

    request_content = {
        "subject": "Unsafe road condition",
        "narrative": "The road requires urgent repair.",
    }
    started = client.post(
        f"/civic/cases/{case_id}/review",
        headers=_auth_header(),
        json=request_content,
    )
    assert started.status_code == 403
    assert "consent" in started.json()["detail"].lower()

    ready = client.post(
        f"/civic/cases/{case_id}/ready",
        headers=_auth_header(),
        json=request_content,
    )
    assert ready.status_code == 409
    assert "consent" in ready.json()["detail"].lower()
    assert cases.get(case_id).status.value == "draft"
