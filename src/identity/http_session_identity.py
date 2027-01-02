"""HTTP identity dependencies for one-use assertions and bounded sessions."""
from __future__ import annotations
from fastapi import Header, HTTPException
from src.identity.context import IdentityContext
from src.identity.session import InvalidSession
from src.identity.session_redis import IdentitySessionStoreUnavailable, RedisIdentitySessionManager


def _token(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authenticated identity required")
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(status_code=401, detail="Authenticated identity required")
    return token


def resolve_session_identity(token: str, request_id: str | None = None) -> IdentityContext:
    try:
        context = RedisIdentitySessionManager.from_environment().resolve(token)
    except InvalidSession as exc:
        raise HTTPException(status_code=401, detail="Authenticated session is invalid or expired") from exc
    except IdentitySessionStoreUnavailable as exc:
        raise HTTPException(status_code=503, detail="Authenticated session service is unavailable") from exc
    return IdentityContext(principal=context.principal, request_id=request_id)


def require_authenticated_assertion(
    authorization: str | None = Header(default=None),
    request_id: str | None = Header(default=None, alias="X-Request-ID"),
) -> IdentityContext:
    token = _token(authorization)
    if "." not in token:
        raise HTTPException(status_code=401, detail="A signed identity assertion is required")
    from src.identity.http_assertion import require_authenticated_identity
    return require_authenticated_identity(authorization=authorization, request_id=request_id)


def require_authenticated_session(
    authorization: str | None = Header(default=None),
    request_id: str | None = Header(default=None, alias="X-Request-ID"),
) -> IdentityContext:
    token = _token(authorization)
    if "." in token:
        raise HTTPException(status_code=401, detail="Authenticated session required")
    return resolve_session_identity(token, request_id)
