"""Document preparation, review, and artifact HTTP routes."""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from src.capabilities.document_review import DocumentReviewRequest
from src.capabilities.letter_drafting import LetterDraftRequest
from src.documents.artifact_service import render_artifact_payload
from src.core.civic_case import CaseEventType
from src.capabilities.document_review import DOCUMENT_APPROVAL_REF_PREFIX
from src.identity.context import IdentityContext
from src.identity.http_assertion import require_authenticated_identity
from src.web.civic_case_dependencies import CAPABILITY, CIVIC_ACTION, CONSENT, DOCUMENT_REVIEW
from src.web.civic_case_models import (
    ArtifactRequest,
    DocumentReviewRequestModel,
    LetterDraftRequestModel,
    serialize_draft,
)

router = APIRouter(tags=["Civic Cases"])


def _draft_response(draft, *, identity: IdentityContext) -> dict[str, object]:
    return serialize_draft(
        draft,
        case_id=draft.case_id,
        submission="not_submitted",
        approval_fingerprint=DOCUMENT_REVIEW.approval_fingerprint(
            draft.document_id, identity=identity, draft_snapshot=draft
        ),
    )

@router.get("/{case_id}/document/draft")
async def build_document_draft(case_id: str, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    try:
        CONSENT.require_active_document_preparation_consent(
            case_id, identity=context
        )
        prepared = CIVIC_ACTION.prepare_document(case_id, identity=context)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Case not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return _draft_response(prepared.draft, identity=context)

@router.post("/{case_id}/document/draft")
async def prepare_structured_document_draft(
    case_id: str,
    request: LetterDraftRequestModel,
    context: IdentityContext = Depends(require_authenticated_identity),
) -> dict[str, object]:
    """Compose one template-backed draft and persist it for citizen review."""
    try:
        CONSENT.require_active_document_preparation_consent(
            case_id, identity=context
        )
        draft_request = LetterDraftRequest(**request.model_dump())
        prepared = CIVIC_ACTION.prepare_document(
            case_id,
            identity=context,
            draft_request=draft_request,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Case not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _draft_response(prepared.draft, identity=context)


@router.post("/{case_id}/document/review")
async def review_document(case_id: str, request: DocumentReviewRequestModel, context: IdentityContext = Depends(require_authenticated_identity)) -> dict[str, object]:
    try:
        CONSENT.require_active_document_preparation_consent(
            case_id, identity=context
        )
        owned_draft = DOCUMENT_REVIEW.get_owned(
            request.document_id, identity=context
        )
        if owned_draft is None or owned_draft.case_id != case_id:
            raise LookupError("Document draft not found")
        draft = DOCUMENT_REVIEW.edit(
            DocumentReviewRequest(document_id=request.document_id, subject=request.subject, body=request.body, reason=request.reason),
            identity=context,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Document draft not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _draft_response(draft, identity=context)

@router.post("/{case_id}/document/artifact")
async def generate_document_artifact(case_id: str, request: ArtifactRequest, context: IdentityContext = Depends(require_authenticated_identity)):
    """Render the finished document ephemerally for immediate citizen download."""
    try:
        CONSENT.require_active_document_preparation_consent(
            case_id, identity=context
        )
        case = CAPABILITY.get_owned(case_id, identity=context)
        if case is None:
            raise LookupError("Case not found")
        draft = DOCUMENT_REVIEW.get_owned(
            request.document_id, identity=context
        )
        if draft is None or draft.case_id != case_id:
            raise LookupError("Document draft not found")
        if case.status.value != "ready":
            raise ValueError("The citizen must approve the reviewed Case before downloading")
        approval_event = next(
            (event for event in reversed(case.events) if event.event_type is CaseEventType.APPROVED),
            None,
        )
        current_fingerprint = DOCUMENT_REVIEW.approval_fingerprint(
            request.document_id, identity=context,
            draft_snapshot=draft, case_snapshot=case,
        )
        if (
            approval_event is None
            or approval_event.source_ref
            != DOCUMENT_APPROVAL_REF_PREFIX + current_fingerprint
        ):
            raise ValueError(
                "The document or its Case evidence changed after approval. "
                "Review and approve the current version before downloading."
            )
        payload = render_artifact_payload(draft, request.document_format)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Document draft not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return Response(
        content=payload.content,
        media_type=payload.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{payload.filename}"',
            "X-Artifact-SHA256": payload.content_sha256,
            "X-Janavani-Delivery": "citizen-download-only",
            "Cache-Control": "no-store, private",
        },
    )


@router.delete("/{case_id}/document/draft/{document_id}")
async def discard_document_draft(
    case_id: str,
    document_id: str,
    context: IdentityContext = Depends(require_authenticated_identity),
) -> dict[str, object]:
    """Delete the owner's temporary review copy after download or cancellation."""
    try:
        CONSENT.require_active_document_preparation_consent(case_id, identity=context)
        discarded = DOCUMENT_REVIEW.discard_owned(document_id, identity=context)
        if not discarded:
            raise LookupError("Document draft not found")
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Document draft not found") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return {"case_id": case_id, "document_id": document_id, "discarded": True}


@router.post("/{case_id}/document/package")
async def prepare_document_package(case_id: str):
    """Retired server-side package path; package generation must not create durable document payloads."""
    raise HTTPException(
        status_code=410,
        detail=(
            "Server-side document packages are retired. Generate and download each document through "
            "the ephemeral document endpoint; Janavani never stores or submits finished documents."
        ),
    )


