"""Signed and replay-protected identity assertion protocol.

HTTP dependencies consume one assertion per request. The API rotates a fresh
assertion with the same absolute expiry so a browser workflow can continue
without reusing a bearer token or extending the trusted gateway session.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass
from typing import Iterable

from .external import ExternalIdentity
from .replay_store import (
    IdentityAssertionReplayStore,
    ReplayProtectionUnavailable,
)


@dataclass(frozen=True)
class IdentityAssertionVerifier:
    secret: bytes
    expected_issuer: str | None = None
    expected_audience: str | None = None
    max_clock_skew_seconds: int = 30
    max_lifetime_seconds: int = 300
    replay_store: IdentityAssertionReplayStore | None = None

    def verify(self, assertion: str) -> ExternalIdentity:
        """Verify and consume an assertion, returning only its identity."""
        identity, _ = self.verify_with_claims(assertion)
        return identity

    def verify_with_claims(
        self, assertion: str
    ) -> tuple[ExternalIdentity, dict[str, object]]:
        """Verify once and return validated claims for a bounded token rotation."""
        try:
            encoded_payload, encoded_signature = assertion.split(".", 1)
            payload_bytes = _b64decode(encoded_payload)
            supplied_signature = _b64decode(encoded_signature)
            expected_signature = hmac.new(
                self.secret, encoded_payload.encode("ascii"), hashlib.sha256
            ).digest()
            if not hmac.compare_digest(supplied_signature, expected_signature):
                raise ValueError("invalid identity assertion signature")
            payload = json.loads(payload_bytes.decode("utf-8"))
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError, TypeError) as exc:
            raise ValueError("invalid identity assertion") from exc

        if not isinstance(payload, dict):
            raise ValueError("identity assertion payload must be an object")
        required = (
            "principal_id", "provider", "subject", "authentication_method",
            "iat", "exp", "jti",
        )
        if any(not payload.get(key) for key in required):
            raise ValueError("identity assertion is missing required fields")
        for key in ("principal_id", "jti"):
            if not isinstance(payload[key], str) or not payload[key].strip():
                raise ValueError(f"{key} must be opaque text")

        try:
            issued_at, expires_at = int(payload["iat"]), int(payload["exp"])
        except (TypeError, ValueError) as exc:
            raise ValueError("identity assertion lifetime is invalid") from exc
        now = int(time.time())
        if issued_at > now + self.max_clock_skew_seconds:
            raise ValueError("identity assertion is issued in the future")
        if expires_at <= now:
            raise ValueError("identity assertion has expired")
        if expires_at <= issued_at or expires_at - issued_at > self.max_lifetime_seconds:
            raise ValueError("identity assertion lifetime is invalid")
        if self.expected_issuer is not None and payload.get("iss") != self.expected_issuer:
            raise ValueError("identity assertion issuer is invalid")
        if self.expected_audience is not None and payload.get("aud") != self.expected_audience:
            raise ValueError("identity assertion audience is invalid")

        if self.replay_store is not None:
            replay_material = "\0".join((
                str(payload.get("iss", "")), str(payload.get("aud", "")),
                str(payload["jti"]),
            ))
            replay_id = hashlib.sha256(replay_material.encode("utf-8")).hexdigest()
            try:
                first_use = self.replay_store.consume(replay_id, expires_at)
            except ReplayProtectionUnavailable:
                raise
            except Exception as exc:
                raise ReplayProtectionUnavailable(
                    "identity assertion replay protection is unavailable"
                ) from exc
            if not first_use:
                raise ValueError("identity assertion has been replayed")

        identity = ExternalIdentity(
            provider=str(payload["provider"]),
            subject=str(payload["subject"]),
            principal_id=payload["principal_id"],
            authentication_method=str(payload["authentication_method"]),
            verified=True,
            scopes=frozenset(_string_values(payload.get("scopes", []))),
            capabilities=frozenset(_string_values(payload.get("capabilities", []))),
        )
        return identity, payload


def issue_rotated_identity_assertion(
    verified_claims: dict[str, object], secret: bytes
) -> tuple[str | None, int]:
    """Issue a new one-use token without extending the gateway's original expiry."""
    now = int(time.time())
    expires_at = int(verified_claims["exp"])
    if expires_at - now <= 5:
        return None, expires_at
    claims = {
        key: verified_claims[key]
        for key in (
            "iss", "aud", "sub", "provider", "subject", "principal_id",
            "authentication_method", "scopes", "capabilities",
        )
        if key in verified_claims
    }
    claims.update({"iat": now, "exp": expires_at, "jti": secrets.token_urlsafe(24)})
    encoded = base64.urlsafe_b64encode(
        json.dumps(claims, separators=(",", ":"), sort_keys=True).encode("utf-8")
    ).rstrip(b"=").decode("ascii")
    signature = hmac.new(secret, encoded.encode("ascii"), hashlib.sha256).digest()
    signed = base64.urlsafe_b64encode(signature).rstrip(b"=").decode("ascii")
    return f"{encoded}.{signed}", expires_at


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def _string_values(values: Iterable[object]) -> list[str]:
    if isinstance(values, (str, bytes)):
        raise ValueError("identity assertion collections must be arrays")
    try:
        return [value for value in values if isinstance(value, str) and value]
    except TypeError as exc:
        raise ValueError("identity assertion collections must be arrays") from exc
