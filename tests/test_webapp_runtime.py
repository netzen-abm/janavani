from fastapi.testclient import TestClient


def test_webapp_registers_case_workspace_routes():
    from src.webapp.main import app

    paths = {getattr(route, "path", "") for route in app.routes}
    assert "/" in paths
    assert "/submit-issue" in paths
    assert "/local-vault/scope" in paths
    assert "/cases/{case_id}/prepare" in paths
    assert "/cases/{case_id}/review" in paths
    assert "/cases/{case_id}/consent" in paths
    assert "/cases/{case_id}/artifact" in paths
    assert "/assets/janavani-case-preparation" in paths


def test_case_creation_requires_explicit_consent_before_calling_api(monkeypatch):
    import src.webapp.main as webapp

    api_calls = []
    monkeypatch.setattr(
        webapp,
        "client_for_request",
        lambda request: api_calls.append(request),
    )
    response = TestClient(webapp.app).post(
        "/submit-issue",
        data={"citizen_input": "A private citizen issue narrative."},
    )

    assert response.status_code == 200
    assert "Local draft required" in response.text
    assert "No Case was created" in response.text
    assert api_calls == []


def test_webapp_case_creation_fails_closed_without_user_identity(monkeypatch):
    from src.webapp.main import app

    monkeypatch.delenv("JANAVANI_WEB_IDENTITY_ASSERTION", raising=False)
    response = TestClient(app).post(
        "/submit-issue",
        data={
            "local_draft_id": "local-12345678-abcd",
            "local_vault_scope": "a" * 64,
            "citizen_input": "The public streetlight has been out for three nights.",
        },
    )
    assert response.status_code == 200
    assert "Sign-in required" in response.text


def test_case_workspace_completes_prepare_review_approval_and_download(monkeypatch):
    import src.webapp.case_workspace as workspace
    from src.webapp.main import app

    calls = []
    source_draft = {
        "document_id": "doc-webapp-test",
        "subject": "Streetlight outage",
        "body": "The streetlight has been out for three nights.",
        "approval_fingerprint": "a" * 64,
        "to": {"name": "Municipal Commissioner", "address": "Municipal Office"},
    }

    class Client:
        identity_assertion = "test-signed-assertion"

        def get_case(self, case_id):
            calls.append(("get_case", case_id))
            return {"case_id": case_id, "case_type": "complaint", "status": "draft"}

        def record_explicit_consent(self, case_id, *, action_id, scope):
            calls.append(("consent", case_id, action_id, scope))
            return {"consent_recorded": True}

        def prepare_structured_document_draft(self, case_id, payload):
            calls.append(("prepare", case_id, payload))
            return dict(source_draft)

        def review_document(self, case_id, **kwargs):
            calls.append(("review_document", case_id, kwargs))
            updated = dict(source_draft)
            updated.update(
                subject=kwargs["subject"], body=kwargs["body"],
                approval_fingerprint="b" * 64,
            )
            return updated

        def start_review(self, case_id, *, subject, narrative):
            calls.append(("start_review", case_id, subject, narrative))
            return {"status": "review", "case_version": 7}

        def mark_ready(self, case_id, *, document_id, document_fingerprint, case_version, explicit_user_approval):
            calls.append(("mark_ready", case_id, document_id, document_fingerprint, case_version, explicit_user_approval))
            return {"status": "ready"}

        def generate_artifact(self, case_id, *, document_id, document_format):
            calls.append(("artifact", case_id, document_id, document_format))
            return b"%PDF-1.4 citizen-owned file"

    monkeypatch.setattr(workspace, "client_for_request", lambda request: Client())
    client = TestClient(app)

    prepared = client.get(
        "/cases/case-test/prepare",
        params={"draft_id": "local-12345678-abcd"},
    )
    assert prepared.status_code == 200
    assert "case-preparation-form" in prepared.text
    assert 'value="complaint.general"' in prepared.text
    assert "/assets/janavani-case-preparation" in prepared.text

    consented = client.post(
        "/cases/case-test/consent",
        data={
            "local_draft_id": "local-12345678-abcd",
            "action_id": "web-preparation-test",
            "explicit_confirmation": "yes",
            "template_id": "complaint.general",
            "subject": "Streetlight outage",
            "issue": "The streetlight has been out for three nights.",
            "recipient_name": "Municipal Commissioner",
            "recipient_address": "Municipal Office",
        },
    )
    assert consented.status_code == 200
    assert "Step 2" in consented.text
    assert ("consent", "case-test", "web-preparation-test",
            "server_processing_for_document_preparation") in calls
    assert any(call[0] == "prepare" and call[2]["template_id"] == "complaint.general" for call in calls)

    reviewed = client.post(
        "/cases/case-test/review",
        data={
            "document_id": "doc-webapp-test",
            "subject": "Corrected subject",
            "body": "Citizen-reviewed document text.",
            "reason": "Citizen correction",
        },
    )
    assert reviewed.status_code == 200
    assert "Step 3" in reviewed.text
    assert 'name="document_fingerprint"' in reviewed.text
    assert ("start_review", "case-test", "Corrected subject",
            "Citizen-reviewed document text.") in calls

    ready = client.post(
        "/cases/case-test/ready",
        data={
            "document_id": "doc-webapp-test",
            "document_fingerprint": "b" * 64,
            "case_version": "7",
            "explicit_approval": "yes",
        },
    )
    assert ready.status_code == 200
    assert "Download PDF" in ready.text
    assert ("mark_ready", "case-test", "doc-webapp-test", "b" * 64, 7, True) in calls

    artifact = client.post(
        "/cases/case-test/artifact",
        data={"document_id": "doc-webapp-test", "document_format": "pdf"},
    )
    assert artifact.status_code == 200
    assert artifact.content == b"%PDF-1.4 citizen-owned file"
    assert artifact.headers["X-Janavani-Delivery"] == "citizen-download-only"
    assert artifact.headers["Cache-Control"] == "no-store, private"
    assert ("artifact", "case-test", "doc-webapp-test", "pdf") in calls


def test_case_workspace_requires_request_identity_before_protected_calls():
    from src.webapp.main import app

    response = TestClient(app).get("/cases/case-private/prepare")
    assert response.status_code == 200
    assert "Sign-in required" in response.text
    assert "Sign in again before preparing a document" in response.text

def test_webapp_owns_the_canonical_drafting_and_saved_format_ui():
    from src.webapp.main import app

    paths = {getattr(route, "path", "") for route in app.routes}

    assert "/ai-drafting" in paths
    assert "/ai-drafting/preview" in paths
    assert "/citizen-formats" in paths
    assert "/citizen-formats/confirm" in paths
    assert not any(path.startswith("/bill-review/") for path in paths)
    assert "/dispatch-objection" not in paths


def test_webapp_serves_the_first_party_local_vault_adapter():
    from src.webapp.main import app

    response = TestClient(app).get("/assets/janavani-local-vault")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/javascript")
    assert "indexedDB.open" in response.text
    assert "JanavaniLocalVault" in response.text
    assert "local-vault/scope" in response.text

    controller = TestClient(app).get("/assets/janavani-local-draft-form")
    assert controller.status_code == 200
    assert controller.headers["content-type"].startswith("application/javascript")
    assert "checkAccountScope" in controller.text

    preparation = TestClient(app).get("/assets/janavani-case-preparation")
    assert preparation.status_code == 200
    assert preparation.headers["content-type"].startswith("application/javascript")
    assert "JanavaniLocalVault" in preparation.text
    assert "explicit_confirmation" in response.text or preparation.text


def test_submit_issue_creates_metadata_shell_without_forwarding_narrative(monkeypatch):
    import src.webapp.main as webapp

    calls = []

    class Client:
        def create_case_shell(self, *, case_type, expected_vault_scope):
            calls.append({
                "case_type": case_type,
                "expected_vault_scope": expected_vault_scope,
            })
            return {"case_id": "case-shell-test", "status": "draft"}

    monkeypatch.setattr(webapp, "client_for_request", lambda request: Client())
    response = TestClient(webapp.app).post(
        "/submit-issue",
        data={
            "local_draft_id": "local-12345678-abcd",
            "local_vault_scope": "a" * 64,
            "case_type": "complaint",
            "citizen_input": "This private narrative must not be sent to the server.",
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "case_id": "case-shell-test",
        "status": "draft",
        "content_transmitted": False,
    }
    assert calls == [{
        "case_type": "complaint",
        "expected_vault_scope": "a" * 64,
    }]


def test_submit_issue_rejects_missing_local_draft_reference_before_api_call(monkeypatch):
    import src.webapp.main as webapp

    calls = []
    monkeypatch.setattr(
        webapp,
        "client_for_request",
        lambda request: calls.append(request),
    )
    response = TestClient(webapp.app).post(
        "/submit-issue",
        data={"case_type": "complaint", "citizen_input": "Private narrative"},
    )
    assert response.status_code == 200
    assert "Local draft required" in response.text
    assert calls == []


def test_local_vault_scope_route_proxies_authenticated_scope(monkeypatch):
    import src.webapp.main as webapp

    class Client:
        def get_local_vault_scope(self):
            return {"scope": "a" * 64}

    monkeypatch.setattr(webapp, "client_for_request", lambda request: Client())
    response = TestClient(webapp.app).get("/local-vault/scope")
    assert response.status_code == 200
    assert response.json() == {"scope": "a" * 64}



def test_home_page_renders_local_draft_workspace_and_storage_disclosure():
    from src.webapp.main import app

    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "local-case-draft-form" in response.text
    assert "/assets/janavani-local-draft-form" in response.text
    assert 'New local draft' in response.text
    assert 'new-local-draft' in response.text
    assert "not encrypted by Janavani" in response.text


def test_local_vault_scope_proxy_is_private_and_uncached(monkeypatch):
    import src.webapp.main as webapp

    class Client:
        def get_local_vault_scope(self):
            return {"scope": "b" * 64}

    monkeypatch.setattr(webapp, "client_for_request", lambda request: Client())
    response = TestClient(webapp.app).get("/local-vault/scope")

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store, private"
    assert response.headers["pragma"] == "no-cache"



def test_webapp_version_reports_its_render_commit(monkeypatch):
    from src.webapp.main import app

    monkeypatch.setenv("RENDER_GIT_COMMIT", "candidate-test-sha")
    response = TestClient(app).get("/version")

    assert response.status_code == 200
    assert response.json() == {
        "surface": "webapp",
        "commit": "candidate-test-sha",
    }
