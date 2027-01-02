# Canonical Accountability Feedback Capability

**Status:** IMPLEMENTATION — bounded migration

## Purpose

Accountability feedback is a shared JanaVani capability for structured citizen experience of a public-service office. It is not a Telegram feature and it is not a complaint-storage shortcut.

## Boundary

```text
Access Surface
    ↓
AccountabilityFeedbackCapability
    ↓
AccountabilityFeedbackRepository
    ↓
Provider Adapter
```

The capability owns input validation, lightweight content screening, canonical feedback identity and the feedback record contract. The repository owns persistence. Access surfaces must not write `database/ratings.jsonl` directly.

## Current implementation

- Canonical domain contract: `src/core/accountability_feedback.py`
- Canonical capability: `src/capabilities/accountability_feedback.py`
- Development repository: `src/storage/repositories/accountability_feedback.py`
- Legacy compatibility adapter: `src/storage/repositories/accountability_feedback_jsonl.py`
- Production aggregate adapter: `src/storage/repositories/postgres_accountability_feedback.py`
- Telegram adapter: `src/commands/rate.py`
- Historical implementation: `archive/legacy/feedback/rate_office.py`
- Active legacy entry point: `src/services/rate_office.py` is fail-closed.

The JSONL adapter preserves the existing `database/ratings.jsonl` representation for recovery. It can contain free-text commentary and a deterministic, unsalted actor hash; that hash is linkable pseudonymous data, not anonymity. Treat JSONL as legacy-only and never use it for real citizen submissions or production.

## Security and privacy

- Ratings are constrained to 1–5.
- Office identifiers and source-channel values are format-constrained before PostgreSQL persistence.
- Commentary receives lightweight screening in the request path but is not retained by the PostgreSQL aggregate provider.
- The PostgreSQL schema stores only opaque feedback ID, office identifier, rating, timestamp and source channel. It does not store commentary, actor references or free-form department labels.
- A later read of the PostgreSQL record therefore has no original narrative. Do not imply that the feedback endpoint is a complaint archive.
- The API response uses `FEEDBACK_ACCEPTED`; it does not claim complete anonymity.
- Do not place citizen narratives, credentials or API tokens in application, proxy, analytics or error logs. Runtime sink verification remains a release gate.
- Feedback submission is a persistence operation; it does not imply external delivery, authority action or resolution of a case.

## Non-goals

This capability does not:
- submit a complaint to a government authority;
- choose a delivery channel;
- transport an external message;
- assert that an allegation is verified;
- mutate a canonical civic case;
- own Telegram, Web, WhatsApp, Android, iOS or DApp business logic.

If a citizen needs a retained narrative, the citizen-controlled Case/document workflow must handle its own explicit content-retention choice. Do not add narrative retention to office-level feedback as a shortcut.

## Archive-first rule

The historical rating service is retained under `archive/legacy/feedback/`. Deletion is deferred until migration evidence demonstrates that recovery, historical-data access and all required compatibility checks are satisfied.
