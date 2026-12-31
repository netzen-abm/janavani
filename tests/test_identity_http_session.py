"""Acceptance tests for one-use assertion exchange and bounded Redis sessions."""
import base64
import hashlib
import hmac
import json
import time

import fakeredis
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.identity.http_assertion import require_authenticated_identity
from src.identity.http_session import router
from src.identity.principal import AuthenticationMethod
from src.identity.replay_store import RedisIdentityAssertionReplayStore
from src.identity.session_redis import RedisIdentitySessionManager


def _assertion(secret: bytes, jti: str = "one-use-assertion") -> str:
    now = int(time.time())
    payload = {
        "iss": "janavani-identity", "aud": "janavani-api",
        "principal_id": "opaque-principal-1", "provider": "trusted-test-gateway",
        "subject": "provider-subject-1", "authentication_method": "passkey",
        "iat": now, "exp": now + 240, "jti": jti,
        "scopes": ["case:read", "case:write"], "capabilities": ["civic:prepare"],
    }
    encoded = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    signature = hmac.new(secret, encoded.encode("ascii"), hashlib.sha256).digest()
    return encoded + "." + base64.urlsafe_b64encode(signature).decode().rstrip("=")


def _runtime(monkeypatch, *, ttl_seconds: int = 900):
    secret = b"test-session-secret"
    server = fakeredis.FakeServer()
    redis_client = fakeredis.FakeRedis(server=server, decode_responses=True)
    manager = RedisIdentitySessionManager("redis://localhost/0", ttl_seconds=ttl_seconds, client=redis_client)
    monkeypatch.setenv("JANAVANI_IDENTITY_ASSERTION_SECRET", secret.decode())
    monkeypatch.setenv("JANAVANI_IDENTITY_REPLAY_REDIS_URL", "redis://localhost/0")
    monkeypatch.setenv("JANAVANI_IDENTITY_ASSERTION_ISSUER", "janavani-identity")
    monkeypatch.setenv("JANAVANI_IDENTITY_ASSERTION_AUDIENCE", "janavani-api")
    monkeypatch.setattr(
        RedisIdentitySessionManager, "from_environment",
        classmethod(lambda cls: manager),
    )

    def replay_store(_url):
        replay = RedisIdentityAssertionReplayStore("redis://localhost/0")
        replay._client = fakeredis.FakeRedis(server=server, decode_responses=True)
        return replay

    import src.identity.http_assertion as assertion_module
    monkeypatch.setattr(assertion_module, "RedisIdentityAssertionReplayStore", replay_store)
    return secret, server, redis_client, manager


def _app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    @app.get("/protected")
    def protected(context=Depends(require_authenticated_identity)):
        return {
            "principal_id": context.principal.principal_id,
            "interface": context.principal.interface,
            "capabilities": sorted(context.principal.capabilities),
        }

    return app


def test_one_use_assertion_exchanges_for_reusable_bounded_session(monkeypatch):
    secret, _server, redis_client, manager = _runtime(monkeypatch)
    client = TestClient(_app())
    assertion = _assertion(secret)
    exchanged = client.post("/identity/sessions/exchange", headers={"Authorization": "Bearer " + assertion})
    assert exchanged.status_code == 200
    assert exchanged.headers["cache-control"] == "no-store, private"
    session_token = exchanged.json()["session_token"]
    assert exchanged.json()["expires_in"] == 900

    first = client.get("/protected", headers={"Authorization": "Bearer " + session_token})
    second = client.get("/protected", headers={"Authorization": "Bearer " + session_token})
    assert first.status_code == second.status_code == 200
    assert first.json()["principal_id"] == "opaque-principal-1"
    assert second.json()["capabilities"] == ["civic:prepare"]

    replay = client.post("/identity/sessions/exchange", headers={"Authorization": "Bearer " + assertion})
    assert replay.status_code == 401
    keys = list(redis_client.scan_iter(match=manager.PREFIX + "*"))
    assert len(keys) == 1
    assert session_token not in keys[0] and session_token not in redis_client.get(keys[0])
    client.close()


def test_session_resolves_across_manager_instances_and_revokes(monkeypatch):
    _secret, server, _redis_client, manager = _runtime(monkeypatch)
    token, ttl = manager.create_session(
        "opaque-principal-2", provider="trusted-test-gateway",
        authentication_method=AuthenticationMethod.PASSKEY,
        scopes=frozenset({"case:read"}), capabilities=frozenset({"civic:prepare"}),
    )
    other = RedisIdentitySessionManager(
        "redis://localhost/0", client=fakeredis.FakeRedis(server=server, decode_responses=True)
    )
    context = other.resolve(token)
    assert context.principal.principal_id == "opaque-principal-2"
    assert context.principal.scopes == frozenset({"case:read"})
    assert 1 <= ttl <= 900
    assert other.revoke(token) is True
    from src.identity.session import InvalidSession
    try:
        manager.resolve(token)
    except InvalidSession:
        pass
    else:
        raise AssertionError("revoked session remained usable")


def test_session_expiry_is_enforced(monkeypatch):
    _secret, _server, _redis_client, manager = _runtime(monkeypatch, ttl_seconds=1)
    token, _ttl = manager.create_session(
        "opaque-principal-3", provider="trusted-test-gateway",
        authentication_method=AuthenticationMethod.PASSKEY,
    )
    time.sleep(1.1)
    from src.identity.session import InvalidSession
    try:
        manager.resolve(token)
    except InvalidSession:
        pass
    else:
        raise AssertionError("expired session remained usable")


def test_session_store_fails_closed_when_redis_is_unavailable():
    import redis
    from src.identity.session_redis import IdentitySessionStoreUnavailable

    class BrokenRedis:
        def get(self, _key):
            raise redis.ConnectionError("unavailable")

    manager = RedisIdentitySessionManager("redis://localhost/0", client=BrokenRedis())
    try:
        manager.resolve("opaque-token")
    except IdentitySessionStoreUnavailable:
        pass
    else:
        raise AssertionError("store outage must fail closed")
