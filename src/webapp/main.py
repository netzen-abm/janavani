import os
from pathlib import Path
from urllib.parse import urlsplit

from fasthtml.common import Link, Script, Style, fast_app
from fastapi.responses import FileResponse, JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from src.ui.brand_assets import register_brand_assets
from src.ui.citizen_format_routes import register_citizen_format_routes
from src.webapp.ai_drafting import register_ai_drafting_routes
from src.webapp.case_workspace import register_case_workspace_routes
from src.webapp.entry_routes import register_webapp_entry_routes
from src.webapp.services.api_client import client_for_request

# Initialize the stateless web interface client.
app, rt = fast_app(
    hdrs=(
        Style("""
            body { padding: 2rem 0; background-color: #f8f9fa; }
            .container { width: min(100% - 2rem, 960px); margin-inline: auto; }
            .header-banner { text-align: center; margin-bottom: 3rem; }
            .brand-lockup { display: flex; align-items: center; justify-content: center; gap: .75rem; margin-bottom: .75rem; }
            .brand-lockup img { display: block; width: 64px; height: 64px; object-fit: contain; flex: 0 0 64px; }
            .brand-lockup h1 { margin: 0; }
            .card { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); margin-bottom: 2rem; }
            .triangle-badge { display: inline-block; padding: 0.25rem 0.75rem; border-radius: 50px; font-size: 0.85rem; font-weight: bold; background-color: #ffe6e6; color: #cc0000; }
        """),
        Link(rel="icon", type="image/svg+xml", href="/favicon.svg"),
        Script(src="/assets/janavani-local-vault"),
    )
)

@rt("/version")
def get_version():
    """Expose the Render commit serving the authenticated WebApp."""
    return JSONResponse({
        "surface": "webapp",
        "commit": os.getenv("RENDER_GIT_COMMIT", "unknown"),
    })


@rt("/assets/janavani-local-draft-form")
def serve_local_draft_form_controller():
    """Serve the first-party browser workspace controller."""
    asset = Path(__file__).parent / "assets" / "janavani-local-draft-form.js"
    return FileResponse(
        asset,
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )


@rt("/assets/janavani-local-vault")
def serve_local_vault_adapter():
    """Serve the versioned first-party browser-local draft adapter."""
    asset = Path(__file__).parent / "assets" / "janavani-local-vault.js"
    return FileResponse(
        asset,
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )


@rt("/assets/janavani-case-preparation")
def serve_case_preparation_controller():
    """Serve the local-vault to Case document-preparation handoff."""
    asset = Path(__file__).parent / "assets" / "janavani-case-preparation.js"
    return FileResponse(asset, media_type="application/javascript",
                        headers={"Cache-Control": "no-cache"})


register_webapp_entry_routes(
    rt, client_factory=lambda request: client_for_request(request)
)
register_case_workspace_routes(rt)
register_ai_drafting_routes(rt)
register_citizen_format_routes(rt, client_factory=lambda request: client_for_request(request))
register_brand_assets(rt)


def _same_origin_session_request(request) -> bool:
    origin = request.headers.get("origin", "")
    try:
        parsed = urlsplit(origin)
        expected = (request.url.scheme.lower(), request.url.netloc.lower())
        supplied = (parsed.scheme.lower(), parsed.netloc.lower())
        return bool(origin and supplied == expected and not parsed.path and not parsed.query and not parsed.fragment)
    except ValueError:
        return False


async def protect_user_generated_responses(request, call_next):
    """Prevent CSRF on cookie-authenticated writes and block caching of citizen responses."""
    session_cookie = request.cookies.get("janavani_identity_session")
    if (
        session_cookie and request.method in {"POST", "PUT", "PATCH", "DELETE"}
        and (
            not _same_origin_session_request(request)
            or request.headers.get("sec-fetch-site", "same-origin").lower() in {"cross-site", "none"}
        )
    ):
        return JSONResponse(
            {"detail": "Cross-origin request rejected"},
            status_code=403,
            headers={"Cache-Control": "no-store, private", "Vary": "Origin"},
        )
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    private_format_page = request.url.path.startswith("/citizen-formats") or (
        request.url.path == "/ai-drafting" and "format_id" in request.query_params
    )
    if request.method in {"POST", "PUT", "PATCH"} or private_format_page:
        response.headers["Cache-Control"] = "no-store, private"
        response.headers["Pragma"] = "no-cache"
    return response


app.add_middleware(BaseHTTPMiddleware, dispatch=protect_user_generated_responses)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.webapp.main:app", host="0.0.0.0", port=8080, reload=True)
