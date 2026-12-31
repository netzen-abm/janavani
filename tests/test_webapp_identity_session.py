"""WebApp session-cookie handoff and CSRF regression tests."""
from types import SimpleNamespace

from fastapi.responses import Response
from fastapi.testclient import TestClient

from src.adapters.janavani_platform_client import client_for_request
from src.webapp.services.identity_session import establish_web_session


def test_browser_assertion_is_exchanged_for_httponly_session_cookie():
    class Client:
        identity_assertion = "signed.one-use.assertion"
        session_token = None

        def exchange_identity_assertion(self):
            self.session_token = "opaque-session-token"
            return {"session_token": self.session_token, "expires_in": 600}

    request = SimpleNamespace(
        cookies={"janavani_identity_assertion": "signed.one-use.assertion"},
        url=SimpleNamespace(scheme="https"),
    )
    response = Response()
    client = Client()
    establish_web_session(request, response, client)
    cookies = response.headers.getlist("set-cookie")
    session_cookie = next(value for value in cookies if value.startswith("janavani_identity_session="))
    assertion_cookie = next(value for value in cookies if value.startswith("janavani_identity_assertion="))
    assert "HttpOnly" in session_cookie and "Secure" in session_cookie and "SameSite=lax" in session_cookie
    assert "Max-Age=600" in session_cookie and "Max-Age=0" in assertion_cookie
    assert client.identity_assertion is None


def test_request_client_prefers_session_cookie_over_assertion():
    request = SimpleNamespace(cookies={
        "janavani_identity_session": "opaque-session-token",
        "janavani_identity_assertion": "old-one-use-assertion",
    })
    client = client_for_request(request)
    assert client.session_token == "opaque-session-token"
    assert client.identity_assertion is None and client.is_authenticated


def test_local_vault_scope_route_sets_session_cookie_once(monkeypatch):
    import src.webapp.main as webapp

    class Client:
        identity_assertion = "signed.one-use.assertion"
        session_token = None

        def exchange_identity_assertion(self):
            self.session_token = "opaque-session-token"
            self.identity_assertion = None
            return {"session_token": self.session_token, "expires_in": 600}

        def get_local_vault_scope(self):
            return {"scope": "a" * 64}

    monkeypatch.setattr(webapp, "client_for_request", lambda _request: Client())
    response = TestClient(webapp.app, base_url="https://testserver").get(
        "/local-vault/scope", cookies={"janavani_identity_assertion": "signed.one-use.assertion"}
    )
    assert response.status_code == 200 and response.json() == {"scope": "a" * 64}
    cookies = response.headers.get_list("set-cookie")
    assert any("HttpOnly" in item and "Secure" in item and "SameSite=lax" in item
               for item in cookies if item.startswith("janavani_identity_session="))
    assert any("Max-Age=0" in item for item in cookies if item.startswith("janavani_identity_assertion="))


def test_session_cookie_mutations_require_same_origin(monkeypatch):
    import src.webapp.main as webapp
    calls = []

    class Client:
        session_token = "opaque-session-token"
        def revoke_session(self):
            calls.append("revoke")
            return True

    monkeypatch.setattr(webapp, "client_for_request", lambda _request: Client())
    client = TestClient(webapp.app, base_url="https://testserver")
    denied = client.post(
        "/logout", cookies={"janavani_identity_session": "opaque-session-token"},
        headers={"Origin": "https://attacker.test"},
    )
    assert denied.status_code == 403 and calls == []
    accepted = client.post(
        "/logout", cookies={"janavani_identity_session": "opaque-session-token"},
        headers={"Origin": "https://testserver", "Sec-Fetch-Site": "same-origin"},
        follow_redirects=False,
    )
    assert accepted.status_code == 303 and calls == ["revoke"]
    assert any("Max-Age=0" in item for item in accepted.headers.get_list("set-cookie")
               if item.startswith("janavani_identity_session="))
