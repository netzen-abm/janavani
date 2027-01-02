"""Review and approval lifecycle HTTP routes; external document submission is not a Janavani capability."""
from __future__ import annotations
import hmac
from fastapi import APIRouter, Depends, HTTPException
from src.identity.context import IdentityContext
from src.identity.http_assertion import require_authenticated_identity
from src.capabilities.document_review import DOCUMENT_APPROVAL_REF_PREFIX
from src.web.civic_case_dependencies import (
    CAPABILITY, CIVIC_ACTION as _CIVIC_ACTION, CONSENT, DOCUMENT_REVIEW,
)
from src.web.civic_case_models import EventRequest, event_result
from src.storage.repositories.civic_case import CivicCaseConcurrencyError

router = APIRouter(tags=["Civic Cases"])

@router.post("/{case_id}/review")
async def start_review(case_id: str, request: EventRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    try:
        CONSENT.require_active_document_preparation_consent(
            case_id, identity=context
        )
        result = _CIVIC_ACTION.start_review(
            case_id, identity=context,
            subject=request.subject, narrative=request.narrative,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Case not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return event_result(result.case, result.case.events[-1].event_type.value)

@router.post("/{case_id}/ready")
async def mark_ready(case_id: str, request: EventRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    try:
        CONSENT.require_active_document_preparation_consent(
            case_id, identity=context
        )
        if not request.explicit_user_approval:
            raise HTTPException(
                status_code=403,
                detail="Explicit approval of this exact document is required.",
            )
        if not request.document_id or not request.document_fingerprint:
            raise HTTPException(
                status_code=422,
                detail="A document ID and current approval fingerprint are required.",
            )
        if request.case_version is None:
            raise HTTPException(
                status_code=422,
                detail="The Case version from the review step is required for approval.",
            )
        draft = DOCUMENT_REVIEW.get_owned(request.document_id, identity=context)
        if draft is None or draft.case_id != case_id:
            raise LookupError("Document draft not found")
        current_fingerprint = DOCUMENT_REVIEW.approval_fingerprint(
            request.document_id, identity=context, draft_snapshot=draft
        )
        if not hmac.compare_digest(current_fingerprint, request.document_fingerprint):
            raise HTTPException(
                status_code=409,
                detail="The document changed after review. Review the current version before approving it.",
            )
        result = _CIVIC_ACTION.approve(
            case_id, identity=context,
            source_ref=DOCUMENT_APPROVAL_REF_PREFIX + current_fingerprint,
            explicit_user_approval=True,
            subject=draft.subject, narrative=draft.body,
            expected_case_version=request.case_version,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except CivicCaseConcurrencyError as exc:
        raise HTTPException(
            status_code=409,
            detail="The Case changed during approval. Review the latest version and approve again.",
        ) from exc
    except PermissionError as exc:
        message = str(exc)
        status = 409 if "approval" in message.lower() or "consent" in message.lower() else 403
        raise HTTPException(status_code=status, detail=message) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return event_result(result.case, result.case.events[-1].event_type.value)

@router.post("/{case_id}/submitting")
async def begin_submission(case_id: str, request: EventRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    raise HTTPException(status_code=409, detail="Janavani never submits documents or petitions. Download the document and send it yourself.")

@router.post("/{case_id}/queued")
async def queue_submission(case_id: str, request: EventRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    raise HTTPException(status_code=409, detail="Janavani never queues or transmits document submissions. Download the document and send it yourself.")

@router.post("/{case_id}/submit")
async def submit_case(case_id: str, request: EventRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    raise HTTPException(status_code=409, detail="Janavani never submits documents or petitions. Download the document and send it yourself.")

@router.post("/{case_id}/acknowledge")
async def acknowledge_case(case_id: str, request: EventRequest, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    return _transition(context, case_id, "case:acknowledge", request)

def _transition(context: IdentityContext, case_id: str, action: str, request: EventRequest) -> dict[str, object]:
    try:
        result = CAPABILITY.transition(
            case_id, action=action, identity=context,
            source_channel=request.source_channel or "webapp",
            source_ref=request.source_ref, notes=request.notes,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Case not found") from exc
    except PermissionError as exc:
        message = str(exc)
        status = 409 if "approval" in message.lower() or "consent" in message.lower() else 403
        raise HTTPException(status_code=status, detail=message) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return event_result(result.case, result.case.events[-1].event_type.value)
