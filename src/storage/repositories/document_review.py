"""Provider-neutral persistence contract for reviewable document drafts."""
from __future__ import annotations

from typing import Protocol
from time import monotonic

from src.core.document_review import DocumentRevision
from src.documents.document_contract import DocumentDraft


class DocumentReviewRepository(Protocol):
    def get(self, document_id: str) -> DocumentDraft | None: ...

    def save(self, draft: DocumentDraft) -> None: ...

    def revisions(self, document_id: str) -> list[DocumentRevision]: ...

    def save_revision(self, revision: DocumentRevision) -> None: ...

    def delete(self, document_id: str) -> None: ...


class InMemoryDocumentReviewRepository:
    """Short-lived reference provider; review payloads expire after 30 minutes."""

    TTL_SECONDS = 30 * 60

    def __init__(self) -> None:
        self._drafts: dict[str, DocumentDraft] = {}
        self._revisions: dict[str, list[DocumentRevision]] = {}
        self._expires_at: dict[str, float] = {}

    def _purge_expired(self, document_id: str) -> None:
        expires_at = self._expires_at.get(document_id)
        if expires_at is not None and expires_at <= monotonic():
            self.delete(document_id)

    def get(self, document_id: str) -> DocumentDraft | None:
        self._purge_expired(document_id)
        return self._drafts.get(document_id)

    def save(self, draft: DocumentDraft) -> None:
        self._drafts[draft.document_id] = draft
        self._expires_at[draft.document_id] = monotonic() + self.TTL_SECONDS

    def revisions(self, document_id: str) -> list[DocumentRevision]:
        self._purge_expired(document_id)
        return list(self._revisions.get(document_id, []))

    def save_revision(self, revision: DocumentRevision) -> None:
        self._purge_expired(revision.document_id)
        if revision.document_id not in self._drafts:
            return
        self._revisions.setdefault(revision.document_id, []).append(revision)
        self._expires_at[revision.document_id] = monotonic() + self.TTL_SECONDS

    def delete(self, document_id: str) -> None:
        self._drafts.pop(document_id, None)
        self._revisions.pop(document_id, None)
        self._expires_at.pop(document_id, None)
