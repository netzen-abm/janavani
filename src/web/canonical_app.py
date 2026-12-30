"""Canonical FastAPI assembly boundary for Janavani.

Surface routers are adapters. Shared civic-case lifecycle semantics live in
``src.core.civic_case`` and are not owned by Web.
"""

import os

from fastapi import FastAPI

from src.config.runtime import validate_runtime_configuration
from src.web.constitutional_router import router as constitutional_router
from src.web.civic_case_router import router as civic_case_router
from src.web.civic_draft_router import router as civic_draft_router
from src.web.citizen_document_formats_router import router as citizen_document_formats_router
from src.web.feedback_router import router as feedback_router
from src.web.land_router import router as land_router
from src.web.sos_router import router as sos_router
from src.web.legislative_router import router as legislative_router


def create_canonical_app() -> FastAPI:
    """Create the canonical FastAPI application."""
    validate_runtime_configuration()
    app = FastAPI(title="Janavani Platform API", version="canonical-m3")

    app.include_router(feedback_router)
    app.include_router(legislative_router)
    app.include_router(constitutional_router)
    app.include_router(land_router)
    app.include_router(sos_router)
    app.include_router(civic_case_router)
    app.include_router(civic_draft_router)
    app.include_router(citizen_document_formats_router)

    @app.middleware("http")
    async def rotate_authenticated_assertion(request, call_next):
        """Return the one-use successor only to the trusted WebApp service."""
        response = await call_next(request)
        successor = getattr(request.state, "janavani_identity_assertion", None)
        if successor:
            response.headers["X-Janavani-Next-Assertion"] = successor
            response.headers["X-Janavani-Identity-Expires"] = str(
                request.state.janavani_identity_expires_at
            )
            response.headers["Cache-Control"] = "no-store, private"
            response.headers["Vary"] = "Authorization"
        elif getattr(request.state, "janavani_identity_rotation_expired", False):
            response.headers["X-Janavani-Identity-Expired"] = "true"
            response.headers["Cache-Control"] = "no-store, private"
        return response

    @app.api_route("/", methods=["GET", "HEAD"], tags=["Platform"])
    async def root() -> dict[str, object]:
        """Return a truthful service landing response instead of a root 404."""
        return {
            "service": "janavani-platform-api",
            "version": "canonical-m3",
            "status": "available",
            "health": "/liveness",
            "version_endpoint": "/version",
            "openapi": "/openapi.json",
            "docs": "/docs",
        }

    @app.get("/liveness", tags=["Platform"])
    async def liveness() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/version", tags=["Platform"])
    async def version() -> dict[str, str]:
        return {
            "service": "janavani-platform-api",
            "version": "canonical-m3",
            "commit": os.getenv("RENDER_GIT_COMMIT", "unknown"),
        }

    return app


app = create_canonical_app()
