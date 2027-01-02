"""Short-lived Redis-backed identity sessions for browser request continuity."""
from __future__ import annotations
import hashlib
import json
import os
import secrets
import time
from typing import Any
import redis
from src.identity.context import IdentityContext
from src.identity.principal import AuthenticationMethod, IdentityMode, Principal
from src.identity.session import InvalidSession


class IdentitySessionStoreUnavailable(RuntimeError):
    """The shared identity session store cannot safely resolve a session."""


class RedisIdentitySessionManager:
    """Store only a hash of the opaque session token in the existing Redis service."""
    PREFIX = "janavani:identity-session:v1:"
    MAX_TTL_SECONDS = 900

    def __init__(self, redis_url: str, *, ttl_seconds: int = 900, client: Any = None):
        if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) or not 1 <= ttl_seconds <= 900:
            raise ValueError("session TTL must be an integer between 1 and 900 seconds")
        if not redis_url.strip() and client is None:
            raise ValueError("identity session Redis URL is required")
        self._ttl = ttl_seconds
        self._client = client or redis.Redis.from_url(
            redis_url.strip(), decode_responses=True,
            socket_connect_timeout=2, socket_timeout=2, retry_on_timeout=False,
        )

    @classmethod
    def from_environment(cls) -> "RedisIdentitySessionManager":
        url = os.getenv("JANAVANI_IDENTITY_REPLAY_REDIS_URL", "").strip()
        if not url:
            raise IdentitySessionStoreUnavailable("identity session store is not configured")
        return cls(url)

    @staticmethod
    def _key(token: str) -> str:
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        return RedisIdentitySessionManager.PREFIX + digest

    def create_session(
        self, principal_id: str, *, provider: str,
        authentication_method: AuthenticationMethod,
        scopes: frozenset[str] = frozenset(),
        capabilities: frozenset[str] = frozenset(),
    ) -> tuple[str, int]:
        if not isinstance(principal_id, str) or not principal_id.strip() or not provider:
            raise ValueError("verified principal and provider are required")
        method = AuthenticationMethod(authentication_method)
        if method is AuthenticationMethod.NONE:
            raise ValueError("authenticated sessions require an authentication method")
        token = secrets.token_urlsafe(48)
        record = {
            "principal_id": principal_id, "provider": provider,
            "session_id": secrets.token_urlsafe(24),
            "authentication_method": method.value,
            "scopes": sorted(scopes), "capabilities": sorted(capabilities),
            "expires_at": int(time.time()) + self._ttl,
        }
        try:
            stored = self._client.set(
                self._key(token), json.dumps(record, separators=(",", ":")),
                nx=True, ex=self._ttl,
            )
        except redis.RedisError as exc:
            raise IdentitySessionStoreUnavailable("identity session store is unavailable") from exc
        if not stored:
            raise IdentitySessionStoreUnavailable("could not create a unique identity session")
        return token, self._ttl

    def resolve(self, token: str) -> IdentityContext:
        if not isinstance(token, str) or not token or len(token) > 512 or "." in token:
            raise InvalidSession("session is invalid")
        try:
            stored = self._client.get(self._key(token))
        except redis.RedisError as exc:
            raise IdentitySessionStoreUnavailable("identity session store is unavailable") from exc
        if stored is None:
            raise InvalidSession("session is invalid or expired")
        try:
            record = json.loads(stored)
            if not isinstance(record, dict) or int(record["expires_at"]) <= int(time.time()):
                raise InvalidSession("session is expired")
            principal_id, provider, session_id = (
                record["principal_id"], record["provider"], record["session_id"]
            )
            method = AuthenticationMethod(record["authentication_method"])
            scopes, capabilities = record["scopes"], record["capabilities"]
            if (
                not isinstance(principal_id, str) or not principal_id
                or not isinstance(provider, str) or not provider
                or not isinstance(session_id, str) or not session_id
                or method is AuthenticationMethod.NONE
                or not isinstance(scopes, list) or not isinstance(capabilities, list)
                or any(not isinstance(item, str) for item in scopes + capabilities)
            ):
                raise ValueError("invalid session record")
        except InvalidSession:
            raise
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise InvalidSession("session record is invalid") from exc
        return IdentityContext(principal=Principal(
            principal_id=principal_id, identity_mode=IdentityMode.AUTHENTICATED,
            interface=provider, authentication_method=method, session_id=session_id,
            scopes=frozenset(scopes), capabilities=frozenset(capabilities),
        ))

    def revoke(self, token: str) -> bool:
        if not isinstance(token, str) or not token or len(token) > 512 or "." in token:
            raise InvalidSession("session is invalid")
        try:
            return bool(self._client.delete(self._key(token)))
        except redis.RedisError as exc:
            raise IdentitySessionStoreUnavailable("identity session store is unavailable") from exc
