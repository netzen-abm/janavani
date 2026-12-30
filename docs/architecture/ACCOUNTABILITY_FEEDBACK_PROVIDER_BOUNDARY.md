# Accountability Feedback Provider Boundary

## Decision

Accountability Feedback is a canonical persisted domain in the shared `ProviderComposition` boundary. Access surfaces use the platform factory; they never choose concrete adapters.

## Supported providers

- `memory` — development and tests only.
- `jsonl` — legacy compatibility/local migration adapter; preserves the historic `database/ratings.jsonl` shape and may contain free-text commentary plus a deterministic pseudonymous actor hash. Do not use it for real citizen submissions or production.
- `postgres` — production aggregate provider using the dedicated `JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN` connection.

Production runtime requires `JANAVANI_ACCOUNTABILITY_FEEDBACK_REPOSITORY_PROVIDER=postgres` and the dedicated DSN. The database login must be `janavani_feedback_service`, with LOGIN, NOSUPERUSER and NOBYPASSRLS. The provider validates this role and the migrated table at startup; migrations own all DDL.

## Persisted data contract

The PostgreSQL table stores only:
- opaque feedback ID;
- format-constrained office identifier;
- 1–5 rating;
- submission timestamp;
- bounded source-channel identifier.

It does **not** persist citizen commentary, actor references or free-form department labels. Commentary is screened in the request path and is available only in the in-memory response object for that request; a subsequent database read returns an empty commentary field. A citizen who needs a narrative record must use the separate citizen-controlled Case/document workflow.

The absence of actor references does not establish complete anonymity. Network logs, timing, small cohorts and other metadata can still create linkability. Logging and deployment observability must separately prove that request bodies and secrets are not captured.

## Access controls

- PostgreSQL uses ENABLE/FORCE ROW LEVEL SECURITY and a service-role-only policy.
- The service role receives SELECT and INSERT only. UPDATE, DELETE and TRUNCATE are not granted.
- The provider checks role identity, LOGIN/NOSUPERUSER/NOBYPASSRLS flags, RLS flags and table privileges at startup.
- The provider never creates tables or roles automatically.
- A missing schema, wrong role, superuser connection or RLS-bypass role fails closed.

## Operations

- Apply `db/migrations/20261230120000_accountability_feedback.sql` only after the restricted database role has been provisioned.
- Verify connection role, grants, RLS and backup/restore before service startup.
- Preserve legacy JSONL history for controlled recovery; no automatic import or destructive conversion is part of this change.
- No public ranking or composite score is authorised by this storage contract. Public aggregation still requires small-cell suppression, reporting windows, abuse controls, methodology and correction procedures.
- Decision-only Follow-Up and Escalation remain outside persistence composition.
- Telegram remains an access surface and does not own provider selection.
