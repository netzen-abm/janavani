"""Secure browser-cookie handoff for the WebApp's canonical API session."""
from __future__ import annotations
from typing import Any
from starlette.requests import Request
from starlette.responses import Response

SESSION_COOKIE = "janavani_identity_session"
ASSERTION_COOKIE = "janavani_identity_assertion"
MAX_SESSION_TTL_SECONDS = 900


def establish_web_session(request: Request, response: Response, client: Any) -> None:
    """Exchange the upstream one-use assertion once, then set an HttpOnly cookie."""
    if getattr(client, "session_token", None) or not getattr(client, "identity_assertion", None):
        return
    result = client.exchange_identity_assertion()
    client.identity_assertion = None
    token, expires_in = result.get("session_token"), result.get("expires_in")
    if (
        not isinstance(token, str) or not token or "." in token
        or not isinstance(expires_in, int) or isinstance(expires_in, bool)
        or not 1 <= expires_in <= MAX_SESSION_TTL_SECONDS
    ):
        raise RuntimeError("Identity gateway returned an invalid session")
    secure = request.url.scheme.lower() == "https"
    response.set_cookie(
        SESSION_COOKIE, token, max_age=expires_in, path="/",
        secure=secure, httponly=True, samesite="lax",
    )
    response.delete_cookie(ASSERTION_COOKIE, path="/", secure=secure, httponly=True, samesite="lax")


def clear_web_session_cookies(response: Response, *, secure: bool) -> None:
    """Clear the assertion and opaque WebApp session cookies."""
    for name in (SESSION_COOKIE, ASSERTION_COOKIE):
        response.delete_cookie(name, path="/", secure=secure, httponly=True, samesite="lax")
