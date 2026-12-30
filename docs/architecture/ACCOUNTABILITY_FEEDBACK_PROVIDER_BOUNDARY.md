# Accountability Feedback Provider Boundary

## Decision

Accountability Feedback is a canonical persisted domain in the shared `ProviderComposition` boundary. Access surfaces use the platform factory; they never choose concrete adapters.

## Supported providers

- `memory` — development and tests only.
- `jsonl` — compatibility/local migration adapter; preserve existing `database/ratings.jsonl` data.
- `postgres` — production provider using the dedicated `JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN` connection.

Production runtime requires `JANAVANI_ACCOUNTABILITY_FEEDBACK_REPOSITORY_PROVIDER=postgres` and the dedicated DSN. The database login must be `janavani_feedback_service`, with LOGIN, NOSUPERUSER and NOBYPASSRLS. The provider validates this role and the migrated table at startup; migrations own all DDL.

## Data and access controls

- The canonical record retains feedback ID, office, rating, sanitised narrative, submission time, optional department and source channel.
- The PostgreSQL table deliberately does not persist `actor_ref`; citizen identity is not required for anonymous office feedback.
- PostgreSQL uses ENABLE/FORCE ROW LEVEL SECURITY and a service-role-only policy.
- The service role receives SELECT and INSERT only. UPDATE, DELETE and TRUNCATE are not granted.
- The provider never creates tables or roles automatically.
- A missing schema, wrong role, superuser connection or RLS-bypass role fails closed.

## Operations

- Apply `db/migrations/20261230120000_accountability_feedback.sql` only after the restricted database role has been provisioned.
- Verify connection role and grants before service startup.
- Preserve JSONL history; no automatic import or destructive conversion is part of this change.
- Decision-only Follow-Up and Escalation remain outside persistence composition.
- Telegram remains an access surface and does not own provider selection.
