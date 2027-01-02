# JANAVANI — CURRENT REPOSITORY AUDIT

**Status:** ACTIVE — EVIDENCE-BASED REGISTER  
**Updated:** 31 December 2026  
**Repository:** `netzen-abm/janavani`  
**Audited candidate:** `feat/canonical-civic-action-vertical-slice` at `83d43059d64af50d6d94c52397204c5964e1ec05`  
**Production baseline inspected:** `main` at `ff3600670065bd5af6008a6edaab22bf20fb9392`  
**Convergence PR:** #226 — open, Draft, base `main`

## 1. Scope and evidence boundary

This register replaces the active 11 August 2026 audit. The original was preserved at `archive/documentation/legacy/REPOSITORY_AUDIT_2026-08-11.md`.

The current review checked repository metadata, the eight active branch refs, the candidate tree, the primary API/WebApp/Dynamic Web/Telegram runtime entrypoints, the Render manifest, targeted tests and documentation references. It is a focused structural/runtime audit—not a literal line-by-line review of every file or a production penetration test.

A GitHub tree scan of the candidate recorded 1,002 tracked file entries. It found:
- no active files under `src/web_mvp/`;
- no remaining zero-byte test placeholders among the five retired modules;
- three zero-byte files remaining outside `archive/`: `database/complaints.jsonl`, `src/conversation/steps/__init__.py`, and `tests/__init__.py`. These were retained because data-file/package-marker semantics must be verified before removal;
- multiple Web-related paths with distinct owners, not one undifferentiated duplicate runtime.

## 2. Branch governance

Exactly eight branch refs were present on 31 December 2026:

`main`, `integration/canonical-platform`, `feat/canonical-case-kernel`, `feat/canonical-civic-action-vertical-slice`, `feat/canonical-sos-contract`, `feat/capability-scoped-consent-agent-enforcement`, `audit/postgres-provider-production-gates`, and `chore/ecosystem-shared-capability-infrastructure`.

No branch was created, force-moved or deleted in this cycle. PR #226 remains Draft and is not approved for merge merely because source-level checks previously passed.

## 3. Canonical runtime ownership

- `src/web/canonical_app.py`: shared canonical HTTP API.
- `src/dynamic_web/main.py`: independent public Dynamic Web discovery/pathway runtime.
- `src/webapp/main.py`: independent authenticated citizen workspace.
- `src/bot_telegram.py`: Telegram application factory and handlers; its executable startup fails closed instead of polling.
- `src/web/telegram_webhook_app.py`: HTTPS webhook ingress.
- `src/web/telegram_inbox_worker.py`: durable inbox processing lifecycle.
- `src/web_dioxus/`: retained Rust/Dioxus browser-client work; not listed as a separately deployed service in the candidate Render manifest.
- `src/web/app.py` and `src/web.py`: compatibility shims, not duplicate business logic owners.

The candidate `render.yaml` declares separate Render services for the API, Dynamic Web and WebApp. Its comments identify an already configured Railway service as Telegram webhook host. The live Railway registration, current deployed commit and end-to-end webhook behavior were not verified in this repository-only review. Do not create a competing webhook registration or infer live operation from a manifest comment.

## 4. Main technical risks — release blockers

| Priority | Finding | Required evidence before acceptance |
|---|---|---|
| P0 | Trusted identity assertion issuer and end-user authentication/session lifecycle are not complete end-to-end | Trusted issuer, key rotation, issuer/audience, replay store, session refresh/revocation, browser cookie protections, expiry and cross-surface principal tests |
| P0 | Production identity replay/session dependencies and durable provider configuration are not proven live | Existing shared Redis and PostgreSQL configuration, fail-closed behavior, real process/restart/concurrency tests, backups and restore evidence |
| P0 | Database RLS/ACL and ownership isolation need resolution | Table/role/operation matrix; least-privilege ACLs; principal context set in the same transaction; owner-A/owner-B/anonymous/delegated and pool-reuse tests in isolated staging |
| P0 | Citizen content must remain device-first unless recovery is explicitly and narrowly opted into | Local vault boundary, explicit purpose-specific recovery consent, encryption, owner-scoped reads, deletion/retention and restart tests |
| P0 | Consent, review, readiness and consequential-action approval must be separate | Exact artifact revision/hash, attachments and destination bound to approval; any change invalidates prior approval |
| P0 | WebApp complete journey and Telegram complete journey are not yet accepted in production | Independent identity → case → review → document export/download → citizen-controlled follow-up; production webhook delivery/retry/restart/idempotency |
| P1 | Telegram inbox temporarily retains encrypted raw update payloads pending/retrying | Minimise fields, retention TTL, access controls, deletion evidence, incident/backup handling and user disclosure |
| P1 | Telegram identity linking and cross-surface continuation require verified bilateral pairing | Expiring one-time challenge, explicit confirmation on both surfaces, revocation and canonical principal mapping |
| P1 | Multiple historical audits/architecture descriptions can contradict runtime ownership | Keep one active structure map and audit register; preserve dated audits as history, append corrections rather than rewriting old findings |

Do not apply RLS migrations or change a live database in this cycle. The production-like Supabase data must be protected. Do not buy new infrastructure or add new paid services without explicit approval.

## 5. Telegram no-polling decision

The candidate has a webhook ingress and encrypted durable inbox implementation. `src/bot_telegram.py` retains the testable application factory but fails closed when executed directly. The candidate Render manifest does not launch the old polling worker; it states that Railway owns the designated webhook host.

This is source/configuration evidence only. Production acceptance still requires checking the actual Railway service, Telegram's registered webhook URL, configured secret token, deployed commit, encrypted inbox persistence, retries/dead-letter behavior, duplicate update handling, outage recovery and restart recovery. Do not call the Telegram API's long-polling method in production.

## 6. Drafting, reusable format memory and training

Keep one surface-neutral drafting capability and a single template catalogue. Use deterministic template-first composition for complaints, grievances, RTI, representations, petitions, objections, contracts and legal-document structures. AI is optional assistance, not the document source of truth.

Format memory must contain only explicit, user-approved structural metadata: template family/version, allow-listed section identifiers and safe generic labels. Do not store citizen prose, PII, evidence, case IDs, legal arguments or sensitive inferences. A separate affirmative choice is required; approval of a document is not AI-training consent.

A future feedback loop should use privacy-minimised corrections and reviewed, provenance-tagged structural examples as few-shot anchors. Human/legal source review, jurisdiction/language metadata, evaluation and rollback are required. Fine-tuning is a later decision, not the immediate delivery path.

## 7. WordPress role and user journey

`https://janavani7.wordpress.com` is the public information, guidance and resource layer. It must not become storage for citizen identity, narratives or evidence. The private drafting workspace belongs in the WebApp and must receive traffic only after its public URL, identity and production acceptance are verified.

The WordPress site currently uses the Twenty Twenty-Five block theme and a four-item block navigation menu. Its homepage already offers clear next steps: understand the process, prepare a document and find official resources. The public document guide explicitly describes the interactive workspace as under verification; do not add a “live drafting” link until that claim becomes true.

## 8. Repository cleanup completed in this cycle

- Archived the remaining `src/web_mvp/` onboarding guide and package marker under `archive/legacy/web_mvp/`, with a manifest explaining the new ownership.
- Archived the obsolete root `docs/architecture.txt` sketch.
- Archived the superseded August repository audit and retained the active `docs/REPOSITORY_AUDIT.md` path as the current register.
- Archived the five verified zero-byte pytest placeholders in a dated retirement record, then removed the empty active test files.
- Kept `database/complaints.jsonl`, `src/conversation/steps/__init__.py` and `tests/__init__.py`; emptiness alone is not evidence they are safe to remove.
- Did not delete branches or merge PRs.

## 9. Immediate execution order

1. Keep PR #226 Draft; refresh exact-head CI, review threads and independent review. Extract only bounded, accepted changes; do not merge its full file set wholesale.
2. Resolve P0 identity/session, RLS/ACL, durable providers, device-first content and artifact-bound approval in isolated test environments.
3. Prove one complete Web civic-action journey with real configured providers and no authority-side auto-submission.
4. Independently prove the Telegram webhook service and inbox lifecycle on its existing host; verify restart, duplicate and provider-failure behavior.
5. Only after both are accepted, connect the public WordPress pathways to the verified public app URL and continue the other independent ecosystem surfaces.

## 10. Completion vocabulary

A feature is not production-ready because its source exists, a preview deploys or unit tests pass. Record the distinct states: designed, implemented, functional, tested, security-verified, privacy-verified and production-ready—with evidence for every transition.
