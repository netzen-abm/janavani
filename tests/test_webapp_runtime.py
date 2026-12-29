from fastapi.testclient import TestClient
from src.webapp.main import app


def test_webapp_home_and_dynamic_routes():
    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/ai-drafting").status_code == 200


def test_webapp_requires_authentication_for_case_workspace():
    client = TestClient(app)
    response = client.get("/cases/case-private/prepare")
    assert response.status_code == 200
    assert "Sign-in required" in response.text


def test_case_workspace_routes_execute_review_consent_and_ephemeral_download(monkeypatch):
    import src.webapp.case_workspace as workspace

    class Client:
        identity_assertion = "test-signed-assertion"

        def get_case(self, case_id):
            return {"case_id": case_id, "status": "draft"}

        def prepare_document_draft(self, case_id):
            return {
                "case_id": case_id, "document_id": "doc-test",
                "subject": "Streetlight outage",
                "body": "The streetlight has been out for three nights.",
            }

        def review_document(self, case_id, **kwargs):
            return {"document_id": kwargs["document_id"], "status": "reviewed"}

        def start_review(self, case_id, **kwargs):
            return {"status": "review"}

        def record_explicit_consent(self, case_id, *, action_id):
            assert action_id == "webapp-consent-test-action"
            return {"status": "ready"}

        def generate_artifact(self, case_id, **kwargs):
            assert kwargs["document_id"] == "doc-test"
            assert kwargs["document_format"] == "pdf"
            return b"%PDF-test-payload"

    monkeypatch.setattr(workspace, "client_for_request", lambda request: Client())
    client = TestClient(app)
    prepared = client.get("/cases/case-test/prepare")
    assert prepared.status_code == 200
    assert "Streetlight outage" in prepared.text
    reviewed = client.post(
        "/cases/case-test/review",
        data={"subject": "Streetlight outage", "body": "The streetlight has been out for three nights.", "reason": "Citizen correction"},
    )
    assert reviewed.status_code == 200
    assert "Draft saved for review" in reviewed.text
    consented = client.post(
        "/cases/case-test/consent",
        data={"explicit_confirmation": "yes", "action_id": "webapp-consent-test-action"},
    )
    assert consented.status_code == 200
    assert "Explicit consent recorded" in consented.text
    artifact = client.post("/cases/case-test/artifact", data={"document_format": "pdf"})
    assert artifact.status_code == 200
    assert artifact.content == b"%PDF-test-payload"
    assert artifact.headers["cache-control"] == "no-store, private"
