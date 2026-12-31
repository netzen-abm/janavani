# JANAVANI — REPOSITORY STRUCTURE & RUNTIME OWNERSHIP

**Status:** ACTIVE — CURRENT OWNERSHIP MAP  
**Updated:** 31 December 2026  
**Repository:** `netzen-abm/janavani`  
**Authority:** Subordinate to `docs/SOURCE_OF_TRUTH.md` and `docs/ARCHITECTURE.md`

## Purpose

This is the practical ownership map for current code. It distinguishes deployed/runtime boundaries from historical, deferred or compatibility code. It does not claim that every listed surface is production-ready.

## Root ownership

| Path | Responsibility |
|---|---|
| `.github/` | CI, security and repository automation |
| `archive/` | Historical/superseded material; not a current runtime |
| `database/` | Static/development seed data only |
| `db/migrations/` | Versioned database schema migrations |
| `docs/` | Canonical architecture, product, security, operations and audit records |
| `planning/` | Active detailed specifications subordinate to canonical documents |
| `scripts/` | Deterministic build, test, deploy and operational scripts |
| `infra/` | Infrastructure and deployment configuration |
| `tests/` | Automated unit, contract, integration and runtime-isolation tests |
| `src/` | Canonical Python application runtime |
| `crates/` | Rust/core implementation direction |
| `api/` | Thin API boundary where explicitly used |

## Shared platform ownership

| Path | Canonical responsibility |
|---|---|
| `src/core/` | Domain contracts, identity primitives and shared trust types |
| `src/capabilities/` | Reusable citizen/governance capabilities; surface-neutral |
| `src/platform/` | Shared composition and provider graph |
| `src/storage/` | Repository contracts and provider adapters |
| `src/security/` | Shared security, input and abuse controls |
| `src/access/` and `src/authorization/` | Authorization policy boundaries; do not create a second policy kernel |
| `src/identity/` | Principal, external identity, assertion and session boundaries |
| `src/documents/` | Document structure, rendering and output artifacts |
| `src/conversation/` | Conversation state and orchestration |
| `src/commands/` | Surface-specific command catalogue and command adapters |
| `src/adapters/` | External transport and platform-client adapters |
| `src/services/` | Transitional/application services only; each file needs named ownership evidence |

## Independent product runtimes

| Runtime | Entry point | Responsibility | Deployment evidence |
|---|---|---|---|
| Canonical API | `src/web/canonical_app.py` | Shared authenticated HTTP API and capability boundary | Present in candidate `render.yaml`; live provider configuration still requires acceptance |
| Public Dynamic Web | `src/dynamic_web/main.py` | Public discovery, pathways and handoff to the private workspace | Separate Render service declared in candidate configuration |
| Citizen WebApp | `src/webapp/main.py` | Authenticated citizen workspace, local-draft controls and document review/export UI | Separate Render service declared in candidate configuration |
| Telegram Bot application factory | `src/bot_telegram.py` — `build_application()` | Telegram handlers and shared capability composition; no polling startup | Constructed by the webhook runtime; factory can be tested independently |
| Telegram webhook ingress | `src/web/telegram_webhook_app.py` | HTTPS webhook validation, bounded payload acceptance and encrypted durable inbox handoff | Candidate configuration identifies an existing Railway webhook host; live registration and end-to-end operation are not yet accepted |
| Telegram inbox worker | `src/web/telegram_inbox_worker.py` | Durable inbox claim, processing, retries and dead-letter handling | Runs within webhook service lifecycle; not Telegram Bot API polling |
| Rust/Dioxus browser client | `src/web_dioxus/` | Deferred browser/WASM client direction | Build/test assets exist; candidate Render manifest does not declare it as a deployed service |

`src/web/app.py` and `src/web.py` are compatibility entrypoints, not separate business-logic owners. New API routes belong in the canonical router boundary and its domain routers. Do not add another Python web application to solve a routing or deployment problem.

## Telegram transport invariant

- Production Telegram updates are received through the HTTPS webhook endpoint only.
- `src/bot_telegram.py` may expose a testable `build_application()` factory; its executable `main()` must fail closed and must not call `run_polling()`.
- The existing Railway webhook host must be confirmed before any provider migration. Never register the same bot token with two competing webhook endpoints.
- The inbox worker's internal database wait/retry loop is not Telegram long polling.
- Keep the polling implementation only as historical/test-only code if one is later proven necessary; it must not be an active production start command.
- A webhook acknowledgement means durably accepted only when encrypted inbox persistence succeeds. It does not mean the citizen request has been completed.

## Canonical request flow

```text
Web / Dynamic Web / WebApp / Telegram webhook
                    |
            API or Adapter boundary
                    |
       Shared capability + policy checks
                    |
       Identity / consent / authorization
                    |
         Provider composition graph
                    |
        Repository / external boundary
```

Surfaces are independently operable. They do not own duplicate Case, Authority, Consent, Drafting, Document, Delivery or Authorization business logic.

## Document drafting and reusable formats

Keep one canonical drafting capability and one governed template catalogue. Complaint, grievance, RTI, representation, petition, objection and legal/contract-oriented structures are template families within that capability—not separate competing drafting engines.

Reusable format memory may persist only allow-listed structure (template/version, section identifiers and safe structural labels) after explicit user choice and confirmation. Do not persist citizen prose, names, addresses, phone/email, case identifiers, evidence, credentials, legal assertions or sensitive inferences. A user's approval of a document is not permission to use it for AI training.

## Deletion and archive rule

1. Read the exact file and inspect all callers.
2. Search imports, runtime references, tests, CI/build and deployment manifests.
3. Identify the canonical replacement and test it.
4. Copy useful historical content into `archive/` with a dated manifest.
5. Remove only the proven-unused active copy.
6. Re-scan references and run the relevant tests/CI.
7. Keep compatibility shims while real callers still need them.

Never delete empty `__init__.py` package markers, data files, migrations or test fixtures solely because they are empty. Verify their runtime/package/data role first.

## Maintainability and branches

The code-line-limit checker and CI apply the repository's maintainability standard where coherent responsibility boundaries permit. Do not split tightly coupled code solely to satisfy a number; preserve invariants and verify behavior after any extraction.

Exactly eight active branches are currently present:

1. `main`
2. `integration/canonical-platform`
3. `feat/canonical-case-kernel`
4. `feat/canonical-civic-action-vertical-slice`
5. `feat/canonical-sos-contract`
6. `feat/capability-scoped-consent-agent-enforcement`
7. `audit/postgres-provider-production-gates`
8. `chore/ecosystem-shared-capability-infrastructure`

The branch inventory was checked on 31 December 2026. Do not create a ninth branch. Retire a branch only after its unique commits are merged or archived, its PR/issues are reconciled and its consumers are proven migrated. The eventual single-`main` end-state follows product readiness, not a shortcut that discards unresolved work.
