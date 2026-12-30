"""Authenticated HTTP identity dependency and per-request assertion rotation."""
from __future__ import annotations

import os

from fastapi import Header, HTTPException, Request

from .adapter import DefaultIdentityAdapter
from .assertions import IdentityAssertionVerifier, issue_rotated_identity_assertion
from .context import IdentityContext
from .replay_store import RedisIdentityAssertionReplayStore, ReplayProtectionUnavailable


def require_authenticated_identity(
    request: Request,
    authorization: str | None = Header(default=None),
    request_id: str | None = Header(default=None, alias="X-Request-ID"),
) -> IdentityContext:
    """Consume one signed assertion and stage a bounded one-use replacement."""
    secret_value = os.getenv("JANAVANI_IDENTITY_ASSERTION_SECRET", "").strip()
    if not secret_value:
        raise HTTPException(
            status_code=503,
            detail="Authenticated identity gateway is not configured",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authenticated identity required")

    replay_url = os.getenv("JANAVANI_IDENTITY_REPLAY_REDIS_URL", "").strip()
    if not replay_url:
        raise HTTPException(
            status_code=503,
            detail="Identity assertion replay protection is not configured",
        )
    expected_issuer = os.getenv("JANAVANI_IDENTITY_ASSERTION_ISSUER", "").strip()
    expected_audience = os.getenv("JANAVANI_IDENTITY_ASSERTION_AUDIENCE", "").strip()
    if not expected_issuer or not expected_audience:
        raise HTTPException(
            status_code=503,
            detail="Identity assertion issuer and audience are not configured",
        )

    secret = secret_value.encode("utf-8")
    try:
        verifier = IdentityAssertionVerifier(
            secret=secret,
            expected_issuer=expected_issuer,
            expected_audience=expected_audience,
            replay_store=RedisIdentityAssertionReplayStore(replay_url),
        )
        external_identity, claims = verifier.verify_with_claims(
            authorization.removeprefix("Bearer ").strip()
        )
        context = DefaultIdentityAdapter().resolve(external_identity)
        next_assertion, expires_at = issue_rotated_identity_assertion(claims, secret)
    except ReplayProtectionUnavailable as exc:
        raise HTTPException(
            status_code=503,
            detail="Identity assertion replay protection is unavailable",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid authenticated identity") from exc

    request.state.janavani_identity_assertion = next_assertion
    request.state.janavani_identity_expires_at = expires_at
    request.state.janavani_identity_rotation_expired = next_assertion is None
    return IdentityContext(principal=context.principal, request_id=request_id)
