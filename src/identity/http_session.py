"""HTTP exchange/revocation routes for bounded authenticated WebApp sessions."""
from __future__ import annotations
from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from src.identity.context import IdentityContext
from src.identity.session_redis import IdentitySessionStoreUnavailable, RedisIdentitySessionManager
from src.identity.http_session_identity import require_authenticated_assertion, require_authenticated_session

router = APIRouter(prefix="/identity/sessions", tags=["Identity Sessions"])
PRIVATE_HEADERS = {"Cache-Control": "no-store, private", "Pragma": "no-cache"}


@router.post("/exchange")
def exchange_identity_assertion_for_session(
    context: IdentityContext = Depends(require_authenticated_assertion),
) -> JSONResponse:
    """Consume one verified assertion and issue a short-lived opaque session."""
    try:
        token, expires_in = RedisIdentitySessionManager.from_environment().create_session(
            context.principal.principal_id,
            provider=context.principal.interface,
            authentication_method=context.principal.authentication_method,
            scopes=context.principal.scopes,
            capabilities=context.principal.capabilities,
        )
    except IdentitySessionStoreUnavailable as exc:
        raise HTTPException(status_code=503, detail="Identity session service is unavailable") from exc
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Identity cannot establish a session") from exc
    return JSONResponse({"session_token": token, "expires_in": expires_in}, headers=PRIVATE_HEADERS)


@router.post("/revoke")
def revoke_identity_session(
    authorization: str | None = Header(default=None),
    _context: IdentityContext = Depends(require_authenticated_session),
) -> JSONResponse:
    """Revoke the current opaque session."""
    token = authorization.removeprefix("Bearer ").strip()
    try:
        revoked = RedisIdentitySessionManager.from_environment().revoke(token)
    except IdentitySessionStoreUnavailable as exc:
        raise HTTPException(status_code=503, detail="Identity session service is unavailable") from exc
    return JSONResponse({"revoked": revoked}, headers=PRIVATE_HEADERS)
