"""HTTP adapter for the shared civic case and civic action capabilities."""
from __future__ import annotations
import hashlib
import hmac
import os
from src.core.consent import ConsentIdempotencyConflictError
from fastapi import APIRouter, Depends, HTTPException, Response
from src.capabilities.civic_case import CivicCaseCreateRequest
from src.identity.context import IdentityContext
from src.identity.http_assertion import require_authenticated_identity
from src.web.civic_case_dependencies import CAPABILITY, CIVIC_ACTION, CONSENT, _COMPOSITION
_CAPABILITY = CAPABILITY
_CIVIC_ACTION = CIVIC_ACTION
_REPOSITORY = _CAPABILITY.repository
_EVIDENCE_REPOSITORY = getattr(_CAPABILITY, "evidence_repository", None)
from src.web.composition import create_web_civic_action_composition
from src.web.civic_case_document_router import router as document_router
from src.web.civic_case_lifecycle_router import router as lifecycle_router
from src.web.civic_case_models import CaseCreateRequest, CaseShellCreateRequest, ConsentRequest, ExplicitConsentRequest, EvidenceRequest, event_result, serialize_case

router = APIRouter(prefix="/civic/cases", tags=["Civic Cases"])
router.include_router(document_router)
router.include_router(lifecycle_router)

def _local_vault_scope(principal_id: str) -> str:
    """Derive the account namespace; this is not an encryption or auth key."""
    secret = os.getenv("JANAVANI_LOCAL_VAULT_SCOPE_SECRET", "").strip()
    if not secret:
        raise HTTPException(
            status_code=503,
            detail="Local vault scope service is not configured",
        )
    return hmac.new(
        secret.encode("utf-8"), principal_id.encode("utf-8"), hashlib.sha256
    ).hexdigest()


@router.get("/local-vault/scope")
async def get_local_vault_scope(
    response: Response,
    context: IdentityContext = Depends(require_authenticated_identity),
) -> dict[str, str]:
    """Return a pseudonymous, stable browser-vault namespace for this principal."""
    response.headers["Cache-Control"] = "no-store, private"
    response.headers["Pragma"] = "no-cache"
    response.headers["Vary"] = "Authorization"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return {"scope": _local_vault_scope(context.principal.principal_id)}


@router.post("/shell")
async def create_case_shell(
    request: CaseShellCreateRequest,
    context: IdentityContext = Depends(require_authenticated_identity),
) -> dict[str, object]:
    """Create an owner-scoped metadata shell bound to this authenticated browser scope."""
    expected_scope = _local_vault_scope(context.principal.principal_id)
    if not hmac.compare_digest(request.expected_vault_scope, expected_scope):
        raise HTTPException(
            status_code=409,
            detail="The signed-in account changed. Refresh the local workspace and retry.",
        )
    try:
        result = _CAPABILITY.create_shell(
            CivicCaseCreateRequest(
                case_type=request.case_type,
                subject=request.case_type.value,
                narrative="",
            ),
            identity=context,
            source_channel="webapp",
        )
        return {"case_id": result.case.case_id, "status": result.case.status.value}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.post("")
async def create_case(request: CaseCreateRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    try:
        result = _CAPABILITY.create(
            CivicCaseCreateRequest(
                case_type=request.case_type, subject=request.subject, narrative=request.narrative,
                jurisdiction=request.jurisdiction, related_organisation_id=request.related_organisation_id,
                related_office_id=request.related_office_id, related_official_id=request.related_official_id,
                related_representative_id=request.related_representative_id, claims=request.claims,
            ),
            identity=context, source_channel="webapp",
        )
        return {"case_id": result.case.case_id, "status": result.case.status.value}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

@router.get("/{case_id}")
async def get_case(case_id: str, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    case = _CAPABILITY.get_owned(case_id, identity=context)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return serialize_case(case)

@router.post("/{case_id}/consent")
async def add_consent(case_id: str, request: ConsentRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    """Attach a previously persisted, active grant owned by this citizen and Case."""
    try:
        result = CONSENT.attach_existing_consent(
            case_id, request.consent_id, identity=context
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Consent grant not found for this Case") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return {
        "case_id": result.case.case.case_id,
        "consent_refs": list(result.case.case.consent_refs),
    }

@router.post("/{case_id}/explicit-consent")
async def record_explicit_consent(
    case_id: str,
    request: ExplicitConsentRequest,
    context: IdentityContext = Depends(require_authenticated_identity),
) -> dict[str, object]:
    """Record a citizen's explicit consent through the canonical consent capability."""
    if not request.explicit_confirmation:
        raise HTTPException(status_code=400, detail="Explicit citizen confirmation is required")
    try:
        result = CONSENT.record_document_preparation_consent(
            case_id, scope=request.scope, identity=context, action_id=request.action_id
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Case not found") from exc
    except ConsentIdempotencyConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "case_id": result.case.case.case_id,
        "status": result.case.case.status.value,
        "consent_id": result.consent.consent_id,
        "scope": request.scope,
        "consent_recorded": True,
        "delivery": "citizen_download_and_self_send",
    }


@router.post("/{case_id}/evidence")
async def add_evidence(case_id: str, request: EvidenceRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    try:
        result = _CIVIC_ACTION.attach_evidence(
            case_id, request.evidence_id, identity=context, source_channel=request.source_channel or "webapp"
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Evidence or case not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return event_result(result.case, result.case.events[-1].event_type.value)
