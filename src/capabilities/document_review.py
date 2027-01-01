"""Shared user review/edit capability for generated document drafts."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
from uuid import uuid4

from src.access.authorization import AuthorizationDecision, AuthorizationRequest, authorize
from src.capabilities.civic_case import CivicCaseCapability
from src.core.document_review import DocumentRevision
from src.core.execution import CapabilityExecutionContext
from src.documents.document_contract import DocumentDraft
from src.identity.context import IdentityContext
from src.storage.repositories.document_review import DocumentReviewRepository

CAPABILITY_ID = "document:review"
DOCUMENT_APPROVAL_REF_PREFIX = "document-approval:v1:"


@dataclass(frozen=True)
class DocumentReviewRequest:
    document_id: str
    subject: str | None = None
    body: str | None = None
    reason: str | None = None


class DocumentReviewCapability:
    """Canonical owner-scoped edit boundary shared by all access surfaces."""

    def __init__(self, repository: DocumentReviewRepository, *, case_capability: CivicCaseCapability) -> None:
        self._repository = repository
        self._case_capability = case_capability

    def get_owned(
        self,
        document_id: str,
        *,
        identity: IdentityContext,
        execution_context: CapabilityExecutionContext | None = None,
    ) -> DocumentDraft | None:
        self._validate_execution_context(execution_context, identity, action="document:read", resource_id=document_id)
        draft = self._repository.get(document_id)
        if draft is None:
            return None
        case = self._case_capability.get_owned(draft.case_id, identity=identity)
        if case is None or document_id not in case.document_refs:
            return None
        return draft

    def approval_fingerprint(self, document_id: str, *, identity: IdentityContext,
                             draft_snapshot=None, case_snapshot=None) -> str:
        """Bind one exact draft and Case snapshot to citizen approval."""
        draft = draft_snapshot or self.get_owned(document_id, identity=identity)
        if draft is None or draft.document_id != document_id: raise LookupError("Document draft not found")
        case = case_snapshot or self._case_capability.get_owned(draft.case_id, identity=identity)
        if (case is None or case.case_id != draft.case_id or
                case.created_by != identity.principal.principal_id or document_id not in case.document_refs):
            raise LookupError("Case not found")
        payload = {
            "schema": "janavani.document-approval.v1",
            "draft": asdict(draft),
            "case": [case.case_id, case.case_type.value, case.jurisdiction, case.claims,
                     case.related_organisation_id, case.related_office_id,
                     case.related_official_id, case.related_representative_id,
                     sorted(case.evidence_refs)],
        }
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
        return sha256(encoded.encode("utf-8")).hexdigest()

    def save_draft(
        self,
        draft: DocumentDraft,
        *,
        identity: IdentityContext,
        execution_context: CapabilityExecutionContext | None = None,
    ) -> DocumentDraft:
        """Persist a newly composed draft through the canonical review repository."""
        self._validate_execution_context(
            execution_context,
            identity,
            action="document:create",
            resource_id=draft.document_id,
        )
        case = self._case_capability.get_owned(draft.case_id, identity=identity)
        if case is None:
            raise LookupError("Case not found")
        if draft.document_id not in case.document_refs:
            self._case_capability.add_document(
                draft.case_id,
                draft.document_id,
                identity=identity,
                source_channel="shared",
            )
        self._repository.save(draft)
        return draft

    def discard_owned(
        self, document_id: str, *, identity: IdentityContext
    ) -> bool:
        """Delete the authenticated owner's temporary server-side review copy."""
        draft = self.get_owned(document_id, identity=identity)
        if draft is None:
            return False
        self._repository.delete(document_id)
        return True

    def edit(
        self,
        request: DocumentReviewRequest,
        *,
        identity: IdentityContext,
        execution_context: CapabilityExecutionContext | None = None,
    ) -> DocumentDraft:
        self._validate_execution_context(
            execution_context, identity, action="document:edit", resource_id=request.document_id
        )
        draft = self.get_owned(request.document_id, identity=identity)
        if draft is None:
            raise LookupError("Document draft not found")
        decision = authorize(AuthorizationRequest(
            context=identity,
            capability=CAPABILITY_ID,
            action="edit",
            resource_id=draft.document_id,
        ))
        if decision is not AuthorizationDecision.ALLOW:
            raise PermissionError("Identity is not authorized to edit the document")
        subject = draft.subject if request.subject is None else request.subject.strip()
        body = draft.body if request.body is None else request.body.strip()
        if not subject or not body:
            raise ValueError("A document requires a subject and body")
        edited = DocumentDraft(
            document_id=draft.document_id,
            document_type=draft.document_type,
            case_id=draft.case_id,
            date=draft.date,
            subject=subject,
            body=body,
            to=draft.to,
            cc=draft.cc,
            sender=draft.sender,
            legal_ground=draft.legal_ground,
            template_id=draft.template_id,
            template_version=draft.template_version,
        )
        revision = DocumentRevision(
            revision_id=f"rev-{uuid4().hex}",
            document_id=edited.document_id,
            case_id=edited.case_id,
            occurred_at=datetime.now(timezone.utc).isoformat(),
            actor_id=identity.principal.principal_id,
            subject=edited.subject,
            body=edited.body,
            reason=request.reason,
        )
        self._repository.save(edited)
        self._repository.save_revision(revision)
        return edited

    @staticmethod
    def _validate_execution_context(
        execution_context: CapabilityExecutionContext | None,
        identity: IdentityContext,
        *,
        action: str,
        resource_id: str,
    ) -> None:
        if execution_context is None:
            return
        if execution_context.identity.principal.principal_id != identity.principal.principal_id:
            raise PermissionError("Execution identity does not match the authenticated identity")
        if execution_context.capability_id != CAPABILITY_ID:
            raise ValueError("Execution capability does not match the Document Review capability")
        if execution_context.action != action:
            raise ValueError("Execution action does not match the Document Review operation")
        if execution_context.resource_id != resource_id:
            raise ValueError("Execution resource does not match the Document Review resource")
