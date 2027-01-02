from src.webapp.services.api_client import JanavaniWebAPIClient


def test_web_client_requires_verified_identity_assertion():
    client = JanavaniWebAPIClient(base_url="http://example.invalid", identity_assertion=None)
    try:
        client._headers()
    except RuntimeError as exc:
        assert "identity" in str(exc).lower()
    else:
        raise AssertionError("Web adapter must fail closed without authenticated identity")


def test_web_client_never_constructs_actor_identity_from_request_data():
    client = JanavaniWebAPIClient(
        base_url="http://example.invalid",
        identity_assertion="verified-assertion",
    )
    assert client._headers() == {"Authorization": "Bearer verified-assertion"}


def test_web_client_ignores_process_wide_identity_assertion(monkeypatch):
    monkeypatch.setenv("JANAVANI_WEB_IDENTITY_ASSERTION", "shared-citizen-identity")
    client = JanavaniWebAPIClient(base_url="http://example.invalid")
    try:
        client._headers()
    except RuntimeError:
        pass
    else:
        raise AssertionError("A process-wide identity assertion must never authenticate web citizens")


def test_web_client_uses_only_request_scoped_gateway_cookie():
    from types import SimpleNamespace
    from src.webapp.services.api_client import client_for_request

    request = SimpleNamespace(cookies={"janavani_identity_assertion": "per-user-signed-assertion"})
    assert client_for_request(request)._headers() == {
        "Authorization": "Bearer per-user-signed-assertion"
    }


def test_web_client_fails_closed_without_gateway_cookie():
    from types import SimpleNamespace
    from src.webapp.services.api_client import client_for_request

    client = client_for_request(SimpleNamespace(cookies={}))
    try:
        client._headers()
    except RuntimeError as exc:
        assert "identity" in str(exc).lower()
    else:
        raise AssertionError("Missing gateway assertion must fail closed")


def test_final_approval_sends_only_document_binding_and_explicit_confirmation(monkeypatch):
    import src.webapp.services.api_client as api_module

    calls = []

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"status": "review", "case_version": 7}

    def fake_post(url, *, json, headers, timeout):
        calls.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        return Response()

    monkeypatch.setattr(api_module.httpx, "post", fake_post)
    client = JanavaniWebAPIClient(
        base_url="https://api.example.test",
        identity_assertion="signed-user-assertion",
    )
    client.start_review("case-123", subject="Water outage", narrative="Supply stopped.")
    client.mark_ready(
        "case-123", document_id="doc-123",
        document_fingerprint="a" * 64, case_version=7, explicit_user_approval=True,
    )

    assert calls[0]["json"] == {
        "subject": "Water outage", "narrative": "Supply stopped."
    }
    assert calls[1]["json"] == {
        "document_id": "doc-123",
        "document_fingerprint": "a" * 64,
        "case_version": 7,
        "explicit_user_approval": True,
    }
    assert all(
        call["headers"] == {"Authorization": "Bearer signed-user-assertion"}
        for call in calls
    )


def test_web_client_create_case_shell_sends_metadata_only(monkeypatch):
    import src.webapp.services.api_client as api_module

    calls = []

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"case_id": "case-shell-123", "status": "draft"}

    def fake_post(url, *, json, headers, timeout):
        calls.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        return Response()

    monkeypatch.setattr(api_module.httpx, "post", fake_post)
    client = JanavaniWebAPIClient(
        base_url="https://api.example.test",
        identity_assertion="verified-user-assertion",
    )
    result = client.create_case_shell(
        case_type="complaint", expected_vault_scope="a" * 64
    )
    assert result["case_id"] == "case-shell-123"
    assert calls[0]["url"] == "https://api.example.test/civic/cases/shell"
    assert calls[0]["json"] == {
        "case_type": "complaint",
        "expected_vault_scope": "a" * 64,
    }
    assert calls[0]["headers"] == {"Authorization": "Bearer verified-user-assertion"}


def test_web_client_fetches_authenticated_local_vault_scope(monkeypatch):
    import src.webapp.services.api_client as api_module

    calls = []

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"scope": "b" * 64}

    def fake_get(url, *, headers, timeout):
        calls.append({"url": url, "headers": headers, "timeout": timeout})
        return Response()

    monkeypatch.setattr(api_module.httpx, "get", fake_get)
    client = JanavaniWebAPIClient(
        base_url="https://api.example.test",
        identity_assertion="verified-user-assertion",
    )
    assert client.get_local_vault_scope() == {"scope": "b" * 64}
    assert calls[0]["url"] == "https://api.example.test/civic/cases/local-vault/scope"
    assert calls[0]["headers"] == {"Authorization": "Bearer verified-user-assertion"}
