# Live Supabase Migration Reconciliation — 1 January 2027

**Status:** READ-ONLY AUDIT / RECONCILIATION REQUIRED  
**Database:** Janavani Supabase project `sysiblufgixbqqsdbywn`  
**Environment:** production-like shared project; PostgreSQL 17.6.1.155, ap-south-1  
**Candidate:** `feat/canonical-civic-action-vertical-slice` at `f27d355a229c871320d143210fcd702060841d2d`

## Decision

The active database migration ledger is authoritative evidence that ten migrations were applied. The checked-in migration directories do not yet provide one clean, version-identical source history for all ten entries. Some applied SQL has close or exact source counterparts under different filenames/versions on the candidate or infrastructure branch; two applied runtime/grant migrations have no matching file in the migration directories inspected.

**Do not apply, replay, renumber, squash or rewrite any production migration as part of this reconciliation.** Do not apply the candidate RLS file or generic RLS-enable statements. The purpose of this record is to identify evidence and the precise source gaps before preparing a reviewed forward-only migration.

No database SQL, schema, grants, policies, roles, migration records or production service settings were changed during this audit.

## Live applied migration ledger

The read-only query of `supabase_migrations.schema_migrations` returned the following ten entries. Each stored migration has one statement-array entry except the first two, which have 17 and 4 statements respectively.

| Applied version | Ledger name | Statements | Source reconciliation |
|---|---|---:|---|
| `20260912100000` | `canonical_case_policy_schema` | 17 | Same-version source file exists on `main` and candidate. |
| `20260913100000` | `submission_idempotency_key` | 4 | Same-version source file exists on `main` and candidate. |
| `20261025100248` | `revoke_excess_public_table_privileges` | 1 | Same-version file exists on `chore/ecosystem-shared-capability-infrastructure`, not on `main` or the candidate. Blob: `f403659072e472486339c0923ac4b1f2db552f7a`. Its SQL matches the live ledger statement content inspected. |
| `20261025141336` | `telegram_update_inbox` | 1 | Candidate has `20261012120000_telegram_update_inbox.sql` (blob `20cc8e591a02a2018e894fc4af7743dfd6cbe8a1`). Filename/version differs; exact statement comparison is still required. |
| `20261025141339` | `telegram_inbox_encrypted_payloads` | 1 | Candidate has `20261025120000_telegram_inbox_encrypted_payloads.sql` (blob `177ab6938fbd84486f838585c5a5dd7b4fde5453`). Filename/version differs; exact statement comparison is still required. |
| `20261025141709` | `janavani_surface_runtime_roles` | 1 | No same-purpose migration file was found in the checked `main`, candidate or infrastructure-branch migration directories. The applied statement creates the Telegram inbox and Civic Case NOLOGIN runtime roles and grants their table operations. Recover/verify its exact source and ownership before further role changes. |
| `20261025142547` | `external_identity_links` | 1 | Candidate and `main` contain `20260920100000_external_identity_links.sql` (blob `a1897de58ddcf8227121ad54bead707036cb052c`). Filename/version differs; exact statement comparison is still required. |
| `20261025142550` | `external_identity_pairings` | 1 | Infrastructure branch contains `20261010120000_external_identity_pairings.sql` (blob `f4d71c642b521c0cb37ca92ec76f18e5f8314a67`); candidate and `main` do not. Filename/version differs; exact statement comparison is still required. |
| `20261025142615` | `janavani_runtime_identity_and_case_grants` | 1 | No same-purpose migration file was found in the checked `main`, candidate or infrastructure-branch migration directories. The live statement creates the NOLOGIN identity-link runtime role and grants it identity-link/pairing DML, plus submission grants to the Case runtime. Recover/verify its exact source and role intent before changing it. |
| `20261026093756` | `revoke_excess_telegram_identity_table_privileges` | 1 | Infrastructure branch contains `20261026110000_revoke_excess_telegram_identity_table_privileges.sql` (blob `1844f26d2d65b5262fcef2f3a666687e80d106fe`). The live SQL content matches the inspected source statement, but the filename/version differs. |

### Other source files are not proof of application

The infrastructure branch also contains:

- `20261026130000_revoke_excess_external_identity_pairing_privileges.sql`, blob `34a37fd96d1edf5b487e01b86e582c5000987c37`.
- `20261026140000_create_civic_authorities.sql`, blob `8769f2c1b6c3224bb47ee7ec87606cb81ad54494`.

Neither version appears in the ten-row live migration ledger. These files must be treated as **not proven applied**. The pairing-revocation SQL is relevant to the current live ACL defect, but must not be manually run outside a reviewed migration/owner plan.

The candidate also contains later migrations for citizen document formats, consent action fingerprints and accountability feedback. Their versions do not appear in the ten-entry live ledger. Their source implementation and CI tests do not prove that those migrations have been applied to this live database.

## Specific live-schema and ACL implications

1. The live `20261025100248` ACL migration removes structural privileges from a defined set of existing public tables, but its statement does not include `external_identity_links` or `external_identity_pairings`.
2. The live `20261026093756` migration revokes `TRUNCATE`, `REFERENCES` and `TRIGGER` on `telegram_update_inbox` and `external_identity_links`; it does not include `external_identity_pairings`.
3. The infrastructure branch's separate pairing ACL migration is not in the live ledger. This aligns with the live finding that `anon`, `authenticated` and `service_role` retain unnecessary `TRUNCATE`, `REFERENCES` and `TRIGGER` privileges on `external_identity_pairings`.
4. PostgreSQL 17 default ACL inspection found extra table privileges granted to `anon`, `authenticated` and `service_role` for objects created by both `postgres` and `supabase_admin`. The existing table-specific revokes do not establish safe defaults for future tables. Owner-specific `ALTER DEFAULT PRIVILEGES` must be designed and tested separately.
5. The live runtime roles `janavani_civic_case_runtime`, `janavani_identity_link_runtime` and `janavani_telegram_inbox_runtime` are NOLOGIN, NOSUPERUSER and NOBYPASSRLS. The separate `janavani_telegram_inbox_login` role exists and inherits the inbox runtime role; its connection and SET ROLE/current_user semantics need explicit verification.
6. The applied identity migration creates `janavani_identity_link_runtime` as NOLOGIN. The environment contract and older RLS candidate refer to a different `janavani_identity_service` role. The live role inventory does not contain that name.
7. `CANDIDATE_20260919_rls_authorization.sql` is not in the applied ledger and is not compatible with the current live schema/role model: it references missing tables `evidence_objects`, `document_artifacts` and `civic_case_audit`; uses the stale identity service role name; and omits RLS policies for `telegram_update_inbox` and `external_identity_pairings`. Do not apply it unchanged.

## Data and exposure evidence captured without selecting content

- `public.civic_cases`: 0 rows.
- `public.telegram_update_inbox`: 31 processed/terminal receipts.
- All 31 inbox rows have `payload IS NULL` and `encrypted_payload IS NULL`.
- The 11 application tables with RLS disabled currently show no ordinary SELECT/INSERT/UPDATE/DELETE effective privileges for `anon` or `authenticated` in the direct privilege probe. This is **not** proof that RLS is correctly configured; equally, it is not evidence that those roles can currently read the rows.
- No raw Telegram message payload, secret or citizen narrative was selected by the audit.

## Next execution sequence

1. Export a versioned, checksum-bearing source manifest for every applied migration. For each version, compare the live statement array with a checked-in Git blob after normalizing only line endings/insignificant whitespace. Preserve exact original statements; do not silently equate different filenames or SQL.
2. Recover the original approved source/change record for `20261025141709` and `20261025142615`. If no original source exists, create a clearly labelled historical reconstruction from the live statement array with its provenance, not an invented retroactive migration.
3. Reconcile the current role graph, LOGIN role, table grants, RLS owner predicates, transaction-local principal binding and pooled-connection cleanup. Build table-by-table policy decisions for Case aggregates, consent, delegation, identity links, pairings and Telegram inbox.
4. Design a **forward-only** ACL/default-privilege correction and RLS activation only after the actual runtime role and owner matrix is reviewed. Do not enable RLS without matching policies and proven application context.
5. Test in an isolated staging database with owner A/owner B, anonymous denial, explicit delegation, actual LOGIN connections, restart, replay/expiry, default-privilege checks and application-level workflows. Use non-owner/NOBYPASSRLS roles.
6. Obtain independent security review before any production migration. Do not use the active shared Supabase project as staging, and do not provision a new paid resource without explicit approval.

## Guardrails

- Read-only audit only; no database mutation or migration was performed.
- No production credentials, SQL secrets or citizen content belong in this document.
- Preserve the eight approved GitHub branch roles and do not delete the quarantined ninth ref until the archive is on `main` and the guarded retirement path can verify it.
- Keep PR #226 Draft. Green candidate CI/preview does not authorize production database changes, webhook registration, polling, service cutover or paid resource provisioning.
