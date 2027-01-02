# 🇮🇳 JANAVANI — MASTER TASK CHECKLIST

**Status:** LIVE MASTER CONTROL DOCUMENT  
**Version:** 1.2  
**Date:** 05 October 2026  
**Scope:** COMPLETE JANAVANI ECOSYSTEM — NOT AN MVP

**Purpose:** Single authoritative checklist for tracking the complete Janavani ecosystem. It records master workstreams, subtasks, dependencies, verification status, and completion evidence.

> **Canonical scope rule:** Janavani is being built as a complete citizen-governance ecosystem. Web, Android, iOS, Telegram Bot, Telegram Mini App, WhatsApp, Messenger, DApp/Web3, AI/non-AI paths, resilient mesh and satellite capabilities are ecosystem surfaces/capabilities. Individual milestones are construction stages, not the product boundary.

> **Completion rule:** A task is not COMPLETE merely because code or documentation exists. Engineering completion requires implementation, tests, repository verification, security/privacy review where applicable, functional verification, and evidence. Design completion is explicitly labelled DESIGN COMPLETE and must not be confused with implementation completion.


## 0G. CURRENT EXECUTION CHECKPOINT — 02 JANUARY 2027 (REVERIFIED)

**Purpose:** This checkpoint supersedes live repository, candidate, review and deployment facts in 0F. Earlier entries remain historical records. This update is documentation-only and is not a production release approval.

### Repository and branch governance
- Default branch: `main`, head `ff3600670065bd5af6008a6edaab22bf20fb9392`.
- Candidate branch: `feat/canonical-civic-action-vertical-slice`, pre-documentation-update head `bdff4f6c814fe2fe6f346cd2cc33e93e0610dede`.
- PR [#226](https://github.com/netzen-abm/janavani/pull/226): OPEN / DRAFT / UNMERGED, base `main`, 568 commits ahead, 221 changed files, +17,026 / -2,234. GitHub's compare endpoint reports the candidate is 568 commits ahead and 0 behind; GitHub mergeability is not release approval.
- Exactly eight physical branch refs were re-queried:
  1. `main`
  2. `integration/canonical-platform`
  3. `feat/canonical-case-kernel`
  4. `feat/canonical-civic-action-vertical-slice`
  5. `feat/canonical-sos-contract`
  6. `feat/capability-scoped-consent-agent-enforcement`
  7. `audit/postgres-provider-production-gates`
  8. `chore/ecosystem-shared-capability-infrastructure`
- All five PR #226 inline review threads are resolved. This is a correction to 0F: the Render manifest thread is also resolved as a code-review thread; its underlying production persistence/runtime acceptance gate remains open.
- All recorded PR review submissions are `COMMENTED`; there are **zero independent APPROVED reviews**. Keep PR #226 Draft.
- Exact-head push workflows and PR workflows were green on the pre-documentation-update head `bdff4f6...`: push CI and preview acceptance; PR CI, Architecture Guard, Dependency Review, Decentralized Capability Verification, Docker, Security CI and preview acceptance. This documentation commit changes the candidate SHA and requires its own fresh workflow evidence. Do not transfer pre-update checks to the new SHA.

### GitHub release-governance control gap
- Active `main` ruleset ID `25706799` currently requires **zero approving reviews**; stale approvals are not dismissed; last-push approval and review-thread resolution are not required; status-check freshness is not strict.
- Its required contexts are currently `Secret Leak Check`, `Python Lint & Test` and `Rust Compilation & Clippy`.
- This does not enforce the project's written independent-review requirement. Repository administration must update the ruleset to require at least one independent approval, dismiss stale approvals, require approval of the latest push, require resolved review threads and enable strict required-status-check freshness. Confirm the correct current CI context names before saving.
- The connected GitHub integration used for this audit exposes ruleset reads but no ruleset update action. No ruleset change was made. Do not represent this administrative control gap as fixed until a fresh GET of the ruleset proves the new settings.

### Candidate verification and duplication
- The pre-update exact candidate workflows are green as listed above. A fresh run must verify the documentation-only candidate commit before its status is described as green.
- The prior exact-tree audit for candidate `bdff4f6...` recorded 1,149 tree entries / 1,005 blobs and five exact-blob duplicate groups. The groups consisted of archived/current copied assets, newline-only or empty placeholders/package markers, and identical archived legacy files. No duplicate non-empty active executable implementation body was established by that exact-blob scan; semantic duplication was not ruled out.
- Do not delete package markers, empty placeholders or archived copies solely because their blobs match. Verify imports, package discovery, history and archive provenance first.
- PR #203 (`integration/canonical-platform`) and PR #204 (`chore/ecosystem-shared-capability-infrastructure`) remain divergent from this candidate. Do not merge either wholesale; selectively extract only unique, verified and still-needed changes.

### Production-versus-preview truth
- Render production service `JanaVani` still tracks `main` at `ff360067...` and runs the canonical API. Its directly listed environment-key names are `SUPABASE_URL` and `SUPABASE_ANON_KEY`; linked environment groups may not be included in that listing.
- Separate Render preview services exist for API, Dynamic Web and WebApp on `feat/canonical-civic-action-vertical-slice`. They are previews, not production citizen-facing services.
- Railway's `janavani-telegram-webhook` service still tracks `chore/ecosystem-shared-capability-infrastructure` and its latest deployment is `SLEEPING`; the separate `telegram-bot` service tracks `main` and is also `SLEEPING`. No Railway volume or bucket was present in the inspected production environment.
- Candidate `src/bot_telegram.py` fails closed against the legacy polling launcher. Main still contains `run_polling(drop_pending_updates=True)` and a Render worker declaration that invokes it. Do not sync/deploy the current main Blueprint or launch that worker. Webhook remains the only approved Telegram Bot API update transport.

### P0 release gates — unchanged and still open
1. **Trusted identity/session:** verify the actual upstream issuer, signing/claims, Redis replay store, session expiry/revocation and cross-instance behaviour (#238, #209).
2. **PostgreSQL authorization:** reconcile migration history, default ACLs, excess privileges and table-specific RLS; prove owner A/owner B/anonymous/delegated access in isolated staging (#242, #211). The active Supabase audit found 11 application tables without RLS policies; direct checks did not show ordinary CRUD access for `anon` or `authenticated`. Do not overstate this as proven public data disclosure. Excess `TRUNCATE`, `REFERENCES` and `TRIGGER` grants on `external_identity_pairings` remain a concrete ACL defect.
3. **Private-content recoverability:** approve either an accurately disclosed local-first workflow or explicit encrypted, owner-scoped durable storage with retention/deletion and restart/backup recovery (#212).
4. **Citizen-controlled lifecycle:** prove consent, review, exact-revision approval and external delivery are separate. Trace all reachability to `SubmissionCapability`; current product mode must not invoke authority-side delivery (#244, #249).
5. **WebApp acceptance:** prove authenticated issue intake → preparation consent → canonical draft → review → approval of the exact artefact → PDF/DOCX download → owner-scoped retrieval after restart (#209).
6. **Telegram acceptance:** prove webhook secret validation, encrypted durable acceptance before HTTP 202, idempotency, post-commit replay safety, restart/lease/retry/dead-letter, bounded shutdown and content-free logging on an independent runtime (#228, #210, #217, #219).
7. **Independent release review:** obtain an independent APPROVED review on the exact current PR head; do not promote on preview CI alone.

### Current next actions
1. Complete the documentation-only candidate update, refresh PR #226 metadata and issue #207 with the exact new SHA, and obtain a fresh exact-head workflow result.
2. Have a repository administrator close the ruleset approval gap, then establish isolated staging for identity, PostgreSQL policy, content recovery and full WebApp acceptance. Keep production services, database, secrets and webhook registration unchanged until the acceptance evidence is approved.

**Status: source candidate remains under review; production release is NOT READY.**


## 0F. CURRENT RELEASE-READINESS CHECKPOINT — 02 JANUARY 2027

**Purpose:** Supersede stale live-state figures in earlier checkpoints while preserving their historical record. This is a controlled execution checkpoint, not production approval.

### Exact repository state — reverified before this update
- Default branch: `main`.
- `main` head: `ff3600670065bd5af6008a6edaab22bf20fb9392`.
- Current integration candidate: `feat/canonical-civic-action-vertical-slice` at `1aa3e81126b24a4095c71625f801a2c4eaaa2b4b`.
- PR [#226](https://github.com/netzen-abm/janavani/pull/226) is OPEN / DRAFT / UNMERGED, base `main`, 221 changed files and 567 commits ahead. GitHub reports it mergeable, but mergeability is not release approval.
- Exactly **eight physical branch refs** were queried immediately before this documentation update. No branch was created, deleted, force-moved or merged.
- Exact-head push workflows passed: CI and Preview Deployment Acceptance. Exact-head pull-request workflows passed: CI, Architecture Guard, Dependency Review, Decentralized Capability Verification, Docker, Security CI and Preview Deployment Acceptance.
- Recorded review submissions are COMMENTED; no independent APPROVED review is recorded. Keep PR #226 Draft.
- No production deployment, Blueprint sync, database migration, service restart, environment-variable change or secret change was performed by this update.

### Duplication audit — candidate tree
- Recursive candidate tree: 1,149 entries.
- Active source/configuration files inspected by extension: 571 (archive paths excluded).
- Two exact-blob duplicate groups were found, both consisting only of zero-byte or newline-only placeholders/data files. No duplicated non-empty active implementation body was identified by this exact-blob scan.
- Do not delete these placeholders solely because their contents match. First establish package/import/test discovery and data-file ownership, then archive with a manifest if they are genuinely obsolete. Exact-blob equality is not a substitute for semantic duplication analysis.

### Release priorities — ordered gates, not additional features

**P0-A — Trusted identity and replay protection**
- Verify the actual trusted identity issuer, signing/claim contract, issuer/audience, key rotation and revocation.
- Verify one-use assertion replay protection and opaque session continuity against the same deployed API and WebApp.
- Missing or unavailable identity/replay dependencies must fail closed.

**P0-B — PostgreSQL authorization and privilege reconciliation**
- Continue [Issue #242](https://github.com/netzen-abm/janavani/issues/242).
- Map every affected table to its capability, exact runtime role and permitted operations.
- Reconcile ACLs/default privileges, especially the confirmed excessive privileges on `external_identity_pairings`.
- Complete the existing principal-context/RLS policy design; prove owner A allow, owner B deny, anonymous deny, explicit delegation only, and pooled-connection context cleanup.
- Use an isolated staging database. Do not blanket-enable RLS or run an unreviewed migration against the production-like database.

**P0-C — Durable citizen content and document recovery**
- Resolve the Case-content privacy/recoverability contract.
- Keep private narrative out of general Case metadata and reusable template records.
- Provide owner-scoped durable content and artifact retrieval with encryption, retention/deletion, transactional references, backup/restore and restart tests.
- Do not treat browser IndexedDB or an in-memory provider as server-side durable recovery.

**P0-D — WebApp end-to-end acceptance**
- On the exact candidate, prove: issue intake → guidance/missing fields → preparation consent → canonical draft → review → approval of a specific revision → PDF/DOCX download → retrieval after restart.
- Prove one principal cannot retrieve another principal's content.
- Preserve the citizen-controlled delivery contract: Janavani prepares and provides the document; the citizen independently sends it. Do not represent a generated/downloaded document as submitted, delivered or acknowledged.

**P0-E — Telegram webhook delivery acceptance**
- Continue [Issue #228](https://github.com/netzen-abm/janavani/issues/228) and [Issue #210](https://github.com/netzen-abm/janavani/issues/210).
- Converge the already-existing webhook implementation selectively; do not build a second webhook or merge a divergent branch wholesale.
- Prove encrypted durable acceptance before HTTP 202, duplicate update idempotency, worker retry/dead-letter, lease recovery, PostgreSQL outage/restart, bounded shutdown and operator visibility without citizen-content logging.
- Prove Telegram and WebApp failure isolation and the shared authorized-principal continuity path.
- Telegram's Bot API is not an end-to-end encrypted citizen channel. Keep the concise privacy notice and route sensitive workflows to the more suitable WebApp path.

**P0-F — Citizen agency and release review**
- Keep preparation consent, document review/approval and external action as separate states.
- Trace and test that the current production-mode journey cannot invoke an authority-side delivery transport.
- Obtain independent security/engineering review and close the release gates before changing PR #226 from Draft or proposing a production rollout.

### Telegram transport policy — webhook now, polling only by an explicit future decision

**Current policy**
- Webhook is the only approved Telegram Bot API update transport for this engineering cycle.
- Candidate `src.bot_telegram.build_application()` remains the shared, transport-neutral handler/application composition point.
- Candidate `src.bot_telegram.main()` fails closed; do not restore an unconditional `run_polling()` call.
- Candidate `src.web.telegram_webhook_app:app` is the webhook ingress. It validates the Telegram secret header and commits updates to the encrypted durable inbox before acknowledging them. Its internal inbox-worker queue polling is database work, not Telegram Bot API `getUpdates`.
- The current `main` branch still contains a legacy `run_polling(drop_pending_updates=True)` start path and a Render worker declaration pointing at it. **Do not sync/deploy that main Blueprint or start that worker.** The `drop_pending_updates=True` argument is particularly unsafe because it discards queued Telegram updates.

**How to preserve polling as a future option without running it now**
- Do not add a second bot, duplicate handlers or a second business workflow. Preserve the shared `build_application()` and keep transport selection outside the domain/capability layer.
- If a later, documented operational requirement justifies polling (for example, a controlled environment that cannot accept inbound HTTPS), add a narrowly scoped, explicit opt-in launcher reusing the same application and handlers. Default must remain webhook; absence/invalid transport configuration must fail closed. This is a future change, not part of the current candidate.
- The future poller must be single-instance for the bot token, protected by an exclusive deployment/lease lock. It must not start while Telegram reports a webhook URL.
- Persist each received update to the same encrypted durable inbox before advancing the long-poll offset. Advance the offset only after durable commit; preserve `update_id` idempotency and replay-safe business effects. Never run independent pollers for one bot token.
- Use long polling with a positive timeout, not short polling. Keep the offset/recovery cursor durable and observable. Do not discard pending updates during a transport change.

**Controlled webhook → polling transition (only after release approval)**
1. Announce a maintenance window; stop new application-level work as appropriate and allow the durable inbox worker to drain or safely retain all accepted updates.
2. Query Telegram `getWebhookInfo`; record the webhook URL, pending update count and last delivery error. Verify the status through the exact production bot identity.
3. Stop the webhook service cleanly and verify no webhook process is still registering or resetting the webhook.
4. Call `deleteWebhook(drop_pending_updates=false)`; verify the webhook URL is empty. Never set `drop_pending_updates=true`.
5. Start exactly one guarded poller. It must persist every returned update before issuing the next offset that confirms it to Telegram.
6. Verify queue lag, update age, duplicate suppression, retry/dead-letter behaviour, restart recovery and operator alerts before ending the maintenance window.

**Rollback polling → webhook**
1. Stop the poller and release its single-instance lock.
2. Verify no `getUpdates` consumer remains.
3. Register the HTTPS webhook using the production secret, `drop_pending_updates=false`, and the approved update types.
4. Verify `getWebhookInfo` reports the intended URL and monitor pending count/error fields and inbox processing.
5. Do not run webhook and polling concurrently. Telegram explicitly defines these two update-receipt methods as mutually exclusive.

**Scale recommendation**
- A larger audience is not, by itself, a reason to switch to polling. Keep webhook as the preferred production transport: Telegram supports a configurable webhook connection count (up to 100), and the existing encrypted inbox provides the intended durable handoff. Scale the webhook ingress and inbox worker under load testing and measured queue-lag/latency SLOs.
- Treat polling as a development/diagnostic or exceptional deployment fallback, not as the normal high-volume scaling strategy. Telegram states that incoming updates are retained for no more than 24 hours, so the Janavani durable inbox, alerting and recovery process remain essential whichever transport is selected.
- Official transport contract: [Telegram Bot API — Getting updates, setWebhook, deleteWebhook and getWebhookInfo](https://core.telegram.org/bots/api).

### Track C — WordPress / public discovery boundary
- WordPress remains the explanatory and navigation front door; Dynamic Web owns public pathway discovery; WebApp owns the private citizen workflow; Telegram remains an independent messaging adapter.
- No live WordPress pages or menus were changed or certified in this checkpoint. Align its primary CTA and handoff only after the WebApp destination, authentication contract and privacy notice are verified.
- Do not move Case narratives or secrets through WordPress links, query strings or public analytics.

### Explicitly deferred
- No new drafting engine or micro-skills. Keep one canonical `LetterDraftingCapability` and one versioned template catalogue.
- Private citizen format models remain owner-scoped structural preferences only, saved after explicit confirmation. Shared few-shot exemplars require separate contribution consent, screening, qualified review, source/jurisdiction/version metadata and revocation governance.
- No fine-tuning yet. First build synthetic/approved evaluation sets, deterministic baselines, and a curated reviewed retrieval corpus. A citizen approving their own document does not consent to shared reuse or model training.
- Android/iOS, WhatsApp, Messenger, DApp/Web3, advanced agents, public scorecards and new observatories remain deferred until the P0 journey is accepted.

### Next two execution actions
1. Resolve the trusted identity, PostgreSQL ACL/RLS, and durable Case-content gates in controlled staging; then demonstrate the full authenticated WebApp document journey and restart/owner-isolation recovery on the exact candidate.
2. Complete Telegram webhook failure/replay/restart acceptance and cross-surface identity continuity; only then request independent review of the candidate. Keep polling disabled throughout.

**Release decision:** preserve exactly eight refs; keep PR #226 Draft; no new feature branch; no production cutover; no main-branch deployment of the legacy polling worker; no production migration or paid resource provisioning without explicit approval.

---
## 0E. LIVE RE-VERIFICATION — 30 DECEMBER 2026

**Purpose:** Reconcile the checklist with the live GitHub state and the exact candidate source/runtime evidence inspected on 30 December 2026. This checkpoint supersedes stale candidate SHA and branch-count references in earlier dated notes; historical entries are retained for traceability.

### Repository and release control — verified live
- Default branch: `main` at `ff3600670065bd5af6008a6edaab22bf20fb9392`.
- Physical branch inventory: exactly **eight** refs. No branch was created, merged, archived, force-moved or deleted during this checkpoint.
  1. `main` — `ff3600670065bd5af6008a6edaab22bf20fb9392`
  2. `integration/canonical-platform` — `74df4120af8ead3f295f3cbea19494d29b5721b4`
  3. `feat/canonical-case-kernel` — `4edf689c542d830eef67e9a1a0ad080b7a5f2909`
  4. `feat/canonical-civic-action-vertical-slice` — `4f20aa6cde28fc11ad2b2ce1e64617c076edb8e2`
  5. `feat/canonical-sos-contract` — `f0d13772f58aef5e10bd84037897247e2935b725`
  6. `feat/capability-scoped-consent-agent-enforcement` — `3a2736b4bc6882493595e2404c11d67cce4680b5`
  7. `audit/postgres-provider-production-gates` — `5fbb59b9cc9ecb794a269352831df4cfa52b97da`
  8. `chore/ecosystem-shared-capability-infrastructure` — `5101aa663a93d200ec8a67b9d2933d5794ff346c`
- PR [#226](https://github.com/netzen-abm/janavani/pull/226) is **OPEN / DRAFT / UNMERGED**, base `main`, head `feat/canonical-civic-action-vertical-slice` at `4f20aa6cde28fc11ad2b2ce1e64617c076edb8e2`; current diff: 178 files, 467 commits ahead.
- Exact-head workflow runs observed as successful: CI `52712146852`; Architecture Guard `52712146849`; Dependency Review `52712146881`; Security CI `52712146832`; Decentralized Capability Verification `52712146911`; Docker `52712146891`; Preview Deployment Acceptance `52712146946`.
- Five inline review threads exist: four resolved and one still unresolved. The outstanding P1 thread is on `render.yaml` and concerns durable Case storage/runtime configuration. All recorded review submissions are COMMENTED; no independent APPROVED review is present.
- The earlier 0D entry names candidate head `6763f00c0b1995a91dbacb744c5e7f31cca094d9`; that is not the live PR head now. Use this 0E SHA as the current repository baseline.

### WebApp and document journey — implemented components, integration still blocked
- `src/webapp/assets/janavani-local-vault.js` stores local drafts in browser IndexedDB. The UI discloses that the browser store is not encrypted by Janavani.
- `POST /submit-issue` creates an owner-scoped metadata-only Case shell. It deliberately does not transmit the narrative; the browser controller associates the Case ID with the local draft and then stops.
- The Case workspace's `GET /cases/{case_id}/prepare` calls the API document-draft GET route without supplying the local draft. The shell contains an empty narrative, so this is not a complete local-draft → canonical document path.
- The API already has a template-backed `POST /civic/cases/{case_id}/document/draft` route that uses the shared `LetterDraftingCapability`. However, the WebApp local-draft journey does not call it, and that route does not itself enforce a prior request-scoped acknowledgement for sending the local narrative to server processing.
- `CaseContentRepository` is explicitly a non-durable content boundary; the candidate includes an in-memory implementation. The document-review contract also includes an in-memory provider, and the current candidate PR body identifies document-review persistence as memory-only. These are not restart-safe acceptance evidence.
- **Decision:** do not connect browser-local narratives to the server-backed Case document route until the consent-before-transfer boundary and a reviewed, owner-scoped, durable staging provider are verified. Do not disguise process memory as device storage or durable Case persistence. Keep document generation/download separate from external submission.

### Identity, persistence and deployment — gates remain open
- Candidate API identity is carried as a request-scoped signed Bearer assertion from the WebApp session cookie; protected routes fail closed without it. Source/tests are not proof that the trusted identity gateway and production assertion/replay configuration are operating in the deployed environment.
- The Render workspace inspection found no managed PostgreSQL or Key Value/Redis instances. The live Render `JanaVani` service still tracks `main` at `ff3600670065bd5af6008a6edaab22bf20fb9392`. The three candidate preview services are separate from production; preview evidence does not authorize production activation.
- No production Blueprint sync, paid-resource provisioning, database role/migration, environment-variable change or production deployment was performed.
- Keep the unresolved PR #226 P1 durable Case-storage review thread open until approved PostgreSQL, least-privilege roles/RLS, replay protection, identity, backup/restore and restart-recovery evidence exist on a controlled staging target.

### Telegram runtime — webhook candidate, polling hazard on main
- On the candidate branch, `src/bot_telegram.py` fails closed rather than starting polling, and candidate `render.yaml` declares a separate webhook service.
- Fresh Railway production inventory on 30 December 2026 confirms `janavani-telegram-webhook` is configured from `chore/ecosystem-shared-capability-infrastructure` at `649d3f36e61ab0db7b9b368737c7ca1d8aa39694`, but its latest deployment is **SLEEPING** and `sleepApplication=true`. The separate `telegram-bot` service is also **SLEEPING** and starts `src.web.canonical_app:app` (not a Telegram polling worker). No Telegram service is currently confirmed online. Railway shows no attached volumes or Railway-managed database resources in this environment; the webhook declares an inbox DSN environment variable, but its actual external target was not inferred. Telegram `getWebhookInfo` was not queried, so webhook registration and pending-update count remain unverified. Do not wake/redeploy either service until the exact webhook code, external inbox durability, sleep policy, update backlog and restart/failure acceptance are verified.
- On `main`, `src/bot_telegram.py` still calls `application.run_polling(drop_pending_updates=True)`, and `render.yaml` still declares `janavani-telegram` with `python src/bot_telegram.py`. Do not sync or deploy that main-branch worker declaration.
- Exact-head Preview Deployment Acceptance passed its CI webhook/inbox/replay checks. This is not proof of production worker completion, PostgreSQL outage recovery, restart recovery or production failure isolation.
- Webhook and long-polling adapters may coexist in source code, but Telegram exposes them as mutually exclusive update-delivery modes for one bot token. Never run them concurrently for the same token. Webhook remains the selected mode for current testing; a future switch to polling must be a controlled stop → delete webhook without dropping pending updates → start exactly one poller sequence, with the reverse sequence for returning to webhook.

### WordPress and shared drafting scope
- WordPress remains the explanatory/navigation and handoff surface; the interactive Case/document workflow remains in the independent WebApp/Dynamic Web runtimes. No WordPress navigation or content was changed in this checkpoint.
- The candidate retains one shared, template-backed drafting capability for civic letters, complaints, RTI, petitions, representations and contracts. Do not create micro-skills or a second drafting engine.
- Citizen-specific reusable structural formats remain subject to the separate owner-isolation, explicit-save, delete and restart-durability gates. Do not store completed drafts, personal data or sensitive narratives as training examples. User-approved, privacy-reviewed outputs may inform a curated, versioned, source-checked evaluation/template corpus; automated model training is not established by the current source.

### Next two proof actions
1. Resolve the P1 durable Case-storage gate on PR #226 and prove identity, RLS/owner isolation, request-scoped consent, restart recovery and the browser-local → Case → review → PDF/DOCX path on the exact candidate in staging.
2. Prove Telegram webhook delivery completion, duplicate/replay idempotency, PostgreSQL failure/restart/retry/dead-letter behavior and Web/API failure isolation on an approved staging runtime; keep polling disabled.

**Release decision:** retain the eight verified refs; keep PR #226 Draft; do not merge, sync the production Blueprint, enable polling, provision paid services or change production until the above gates and independent approval pass.

---

## 0D. CURRENT EXECUTION UPDATE — 30 DECEMBER 2026

**Scope:** Exact-head verification and bounded implementation of canonical Accountability Feedback persistence. This checkpoint records candidate evidence only; it does not authorise production activation.

### Verified repository, branch and candidate state
- Physical branch inventory: exactly eight approved refs. No branch was created, merged, archived or deleted in this cycle.
- PR [#226](https://github.com/netzen-abm/janavani/pull/226) remains OPEN / DRAFT, based on `main`. Candidate head: `6763f00c0b1995a91dbacb744c5e7f31cca094d9`.
- Exact-head CI run [#5331](https://github.com/netzen-abm/janavani/actions/runs/52700587283) passed: Python lint/test job (including canonical tests, live PostgreSQL RLS isolation, backup/restore and restart durability), Rust Compilation & Clippy, and branch-budget check.
- Exact-head preview acceptance run [#306](https://github.com/netzen-abm/janavani/actions/runs/52700587406) passed both the deployed WebApp/Dynamic Web/API journey and Telegram webhook, encrypted inbox and replay acceptance.
- Four of five existing PR review threads are resolved. The remaining thread is the production durable Case-storage gate. Recorded PR reviews are COMMENTED; independent maintainer approval is not yet present.

### Accountability Feedback implementation
- The existing canonical `AccountabilityFeedbackCapability` and provider boundary are retained; no parallel feedback engine was created.
- Candidate adds `PostgresAccountabilityFeedbackRepository` and migration `db/migrations/20261230120000_accountability_feedback.sql`.
- PostgreSQL requires the separately provisioned `janavani_feedback_service` LOGIN role with NOSUPERUSER and NOBYPASSRLS. Migration enables and forces RLS; the provider validates the role, RLS state and SELECT/INSERT-only privileges. The provider does not create roles or schema automatically.
- Production runtime requires `JANAVANI_ACCOUNTABILITY_FEEDBACK_REPOSITORY_PROVIDER=postgres` and the separate `JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN`; candidate Render declarations exist for canonical API and Telegram webhook.
- Web API now reuses one feedback capability/repository per FastAPI process rather than constructing a new in-memory repository on every request. POST→GET aggregate behavior has regression coverage.
- The new PostgreSQL record omits `actor_ref`; free-text commentary can still contain identifying or sensitive information. Do not describe feedback as anonymous solely because actor references are not stored. PII minimisation, retention, deletion/export and audit lifecycle remain incomplete.

### Runtime and production distinction
- Render account inspection found no managed PostgreSQL or Key Value instances. The live `JanaVani` service still tracks `main`; its visible environment key list contains only `SUPABASE_URL` and `SUPABASE_ANON_KEY`.
- Candidate Render manifest has not been synced to the live service. No production role, DSN, migration, environment variable, deployment or customer data was changed.
- Exact-head preview acceptance is candidate evidence, not proof that the live production service is running this candidate.

### Duplication and scope audit
- Static tree scan covered 318 active Python/Rust source files. One repeated-content group consists of package `__init__` files and newline-only legacy storage placeholders; no duplicated non-empty active implementation body was identified. These placeholders were not deleted without dependency evidence.
- Existing WordPress navigation was not changed. WordPress remains the explanatory/handoff surface; WebApp owns interactive case and draft workflows.
- Multilingual/accessibility work remains NOT STARTED. Do not claim the 22-language rollout is implemented.

### Next proof gates
1. Provision the approved staging persistence dependencies and restricted database roles; rehearse backup/restore, apply the feedback migration in staging, and verify role, RLS, restart and recovery before any production proposal.
2. Complete public submission authentication, rate limiting/idempotency and abuse controls, free-text privacy/retention/deletion policy, and an independent review. Keep public rankings and composite scores disabled until measurement methodology and disclosure safeguards are validated.

**Release decision:** PR #226 remains Draft and unmerged. The eight-branch invariant is satisfied. Production activation is blocked by missing runtime resources/configuration, privacy/retention controls, and independent review.

## 0C. CURRENT EXECUTION UPDATE — 01 NOVEMBER 2026

**Purpose:** Record the latest repository, CI, and runtime evidence without replacing historical checkpoints. This is a source/runtime checkpoint, not a production-readiness declaration.

### Verified repository and CI state
- A fresh GitHub branch query returned exactly eight physical branch refs: `main`, `integration/canonical-platform`, `chore/ecosystem-shared-capability-infrastructure`, `audit/postgres-provider-production-gates`, `feat/canonical-case-kernel`, `feat/canonical-civic-action-vertical-slice`, `feat/canonical-sos-contract`, and `feat/capability-scoped-consent-agent-enforcement`.
- PR [#226](https://github.com/netzen-abm/janavani/pull/226) is still Draft/open/unmerged. It contains the existing shared deterministic drafting catalogue, Dynamic Web/WebApp journeys, consent-gated optional AI, and webhook-only Telegram candidate.
- The current PR-head workflow checks inspected during this audit passed: CI (run `41218279479`), preview acceptance (run `41218279491`), Security CI (`41218279478`), Architecture Guard (`41218279598`), Dependency Review (`41218279634`), and Docker (`41218279475`). Passing checks establish tested candidate evidence, not full production readiness.
- The candidate branch already contains a bounded Telegram inbox connection timeout and exception-safe worker shutdown. Do not create a duplicate fix.

### Production/runtime blockers
- Railway production service `janavani-telegram-webhook` is currently reported as **SLEEPING**. Its latest deployed revision is on `chore/ecosystem-shared-capability-infrastructure` at `649d3f36e61ab0db7b9b368737c7ca1d8aa39694`.
- Railway logs show webhook POSTs returning HTTP 202 on earlier dates, but the 202 response confirms durable inbox acceptance only. Shutdown logs on 31 October show `psycopg.errors.ConnectionTimeout` while the inbox worker was claiming work, followed by application shutdown failure. Delivery completion, restart recovery, dead-letter behavior, and production database availability remain unaccepted.
- The deployed `chore/ecosystem-shared-capability-infrastructure` code does not yet contain the candidate's complete shutdown guard/connection timeout. Production must not be redeployed or switched to candidate code until the current database route and recovery path are proved in a safe environment.
- The separate Railway `telegram-bot` service is also sleeping. The current `main` branch's `src/bot_telegram.py` still exposes a `run_polling()` entry point; the candidate changes that entry point to fail closed. Do not start the polling entry point or enable a polling service.
- Cloudflare Worker `janavani` exists, but the inspected settings have no bindings or secret bindings, workers.dev is disabled, and no Worker domains were returned. It is not yet a verified public application entry point.
- Citizen-owned saved document structures are present in candidate source, but authenticated save/list/read/delete, cross-owner denial, deployed persistence, and restart durability are not yet accepted. Keep Issue [#231](https://github.com/netzen-abm/janavani/issues/231) open and fail closed; no in-memory production fallback.
- The public WordPress site is the explanatory/content surface. The Dynamic Web and WebApp remain separate product runtimes; do not move citizen drafting or application business logic into WordPress page content.

### Release decision
- Keep PR #226 Draft and unmerged until deployment/runtime gates are satisfied.
- Keep exactly eight physical branch refs. Do not delete, merge, or create branches to force the count.
- Do not enable polling, change production service settings, apply database migrations, provision paid resources, attach public Cloudflare routes, or publish new WordPress content as part of this checkpoint.

### Next two proof gates
1. **Telegram reliability:** establish approved database reachability and service availability; test authenticated webhook acceptance, encrypted inbox delivery, duplicate/replay idempotency, connection outage, restart, retry/dead-letter, and graceful shutdown against the candidate code before considering production convergence.
2. **Private reusable document formats:** configure the approved trusted identity/replay-protection and least-privilege persistent-storage boundary, then prove explicit-save confirmation, owner A save/read, owner B denial, deterministic reuse without an AI call, delete, and restart durability on a deployed staging service.

## 0B. CURRENT EXECUTION UPDATE — 23 OCTOBER 2026

**Current objective:** converge the shared civic-action workflow, verify WebApp and Telegram independently, and retire one proven redundant branch without creating a tenth branch.

### Current branch-policy transition
- Target: exactly **eight active branch roles**.
- Live physical inventory at last GitHub check: **nine refs**. Do not report the target achieved until a fresh GitHub query returns eight.
- Eight intended active roles: `main`, `integration/canonical-platform`, `feat/canonical-case-kernel`, `feat/canonical-civic-action-vertical-slice`, `feat/canonical-sos-contract`, `feat/capability-scoped-consent-agent-enforcement`, `audit/postgres-provider-production-gates`, `chore/ecosystem-shared-capability-infrastructure`.
- `feat/canonical-capability-execution-envelope` is a narrowly scoped retirement-only transition ref. It is verified as zero commits ahead of `main`, one behind, with no differing files; the controlled post-merge job must archive the exact head, verify no remaining open PR or unique tree/commit work, delete the ref, and prove eight physical refs remain.
- Branch-budget CI expects eight and has a retirement-only path for policy files on the transition branch. The branch remains physically present until the governance PR merges and the protected workflow completes. Do not simulate deletion or lower the gate before the ref is actually gone.
- Future single-`main` consolidation remains gated on product readiness and cross-surface acceptance.

### Current delivery blockers
1. Approve the explicit Case-content privacy/retention/recovery contract (Issue #212).
2. Verify trusted identity assertion issuance/session-cookie setup and deploy the actual authenticated WebApp runtime (Issue #209).
3. Prove Telegram workflow behavior across process restart: durable inbox does not itself persist process-local conversation state (Issue #210).
4. Prove the deployed WebApp and Telegram citizen journeys, owner isolation, review/consent, replay and failure isolation (Issue #207).
5. Complete the controlled branch retirement and verify exactly eight refs.

### Latest verification baseline
Candidate integration head `c0d64261c731a1d392c4235a494c3d576b5312b4` passed PR CI and push CI: 673 Python tests passed, 2 warnings, and the full canonical suite including Rust/integration stages passed. Security CI, Docker, Dependency Review, Architecture Guard, and CodeQL JavaScript/TypeScript, Python, Rust and Actions analyses passed. These checks do not establish production deployment or complete citizen-journey acceptance.

## 0A. EXECUTIVE REBASELINE — 08 OCTOBER 2026

**Decision:** Convergence before expansion. The ecosystem scope remains unchanged; the immediate objective is to make one canonical civic-action system correct, durable, testable and reusable across independent surfaces.

### P0 — Canonical correctness / release blockers
1. **Case/content → lifecycle → submission cascade** — resolve remaining failures, then rerun the canonical suite.
2. **Runtime truth** — verify canonical Web/API entry point, Telegram runtime, restart/recovery behavior and deployment startup.
3. **PostgreSQL/RLS** — prove cross-user isolation, provider contract behavior, migration/rollback, backup/restore and failure recovery.
4. **Security/privacy** — verify authorization, consent, data minimization, session expiry, logging redaction and device/local-data boundaries.

### P1 — Independent failure isolation
After P0 is green, isolate and fix only genuinely independent failures:
- identity/authentication/authorization;
- PostgreSQL/RLS/provider runtime;
- AI provider/routing;
- session expiry/recovery;
- Rust/Python/domain parity.

These must not be coupled into a new universal orchestration layer.

### P2 — Shared capability convergence
- Case, Evidence, Authority, Document, Consent, Submission and Tracking remain canonical shared capabilities.
- Surface adapters consume capabilities; they do not reimplement them.
- Split code only at boundaries of change, trust, persistence, provider dependency or independent reuse.
- Keep tightly coupled invariants together.

### P3 — First complete civic-action vertical slice
**Issue → Case → Authority → Evidence → Document → Review → Consent → Submission → Acknowledgement → Tracking → Follow-up/Outcome.**

The Dynamic Web is the first proving surface, while Telegram remains independently operable. Neither becomes the platform core.

### P4 — Ecosystem expansion
Only after the canonical slice is green: Mini App, WhatsApp/Messenger, Android/iOS, AI/RAG/Agentic expansion, DApp/Web3, resilience/mesh/satellite and advanced governance capabilities.

### P5 — Repository hygiene
- Exactly **eight active branch roles** are the target; the current live inventory still has nine physical refs until the guarded retirement workflow deletes the transition branch.
- No blind merge or deletion of historical work.
- Preserve useful work, selectively extract unique changes, verify, then retire/archive references.
- Do not create another architecture generation merely to solve an existing convergence problem.

### Explicit next two steps
1. **Resolve the remaining Case/content → lifecycle → submission cascade and rerun the canonical suite.**
2. **Once that cascade is green, isolate the genuinely independent failures—identity, PostgreSQL/RLS, AI provider, session expiry and Rust parity—without introducing architectural coupling.**

### Branch policy
The eight approved active branch roles are: main, integration/canonical-platform, feat/canonical-case-kernel, feat/canonical-civic-action-vertical-slice, feat/canonical-sos-contract, feat/capability-scoped-consent-agent-enforcement, audit/postgres-provider-production-gates, chore/ecosystem-shared-capability-infrastructure. The canonical-capability-execution-envelope ref is retirement-only until its guarded post-merge deletion is verified.

### Evidence baseline from live GitHub audit
- Nine physical refs were observed at the beginning of the 23 October transition; the target is eight, and current compliance requires post-merge deletion plus a fresh inventory.
- feat/canonical-capability-execution-envelope is zero commits ahead and has no differing files, so it is being retired through the guarded archive-before-delete workflow; do not treat it as an active role.
- integration/canonical-platform contains unique work but is deeply behind main; do not wholesale-merge.
- Case-kernel, civic-action and SOS branches contain historical/divergent work; selectively extract only missing, still-valid changes.
- Consent/agent and PostgreSQL-gate branches contain unique work but are based on old generations; re-evaluate against current contracts before integration.
- PR #203 remains a convergence review vehicle and is not merge-ready merely because it is mergeable.


---

# 0. CHECKLIST GOVERNANCE

- [x] 0.1 Keep this file in GitHub as the canonical master checklist.
- [x] 0.2 Every major capability/workstream has a master task ID.
- [x] 0.3 Every master task contains explicit subtasks.
- [x] 0.4 Use status vocabulary: `NOT STARTED / IN PROGRESS / BLOCKED / VERIFYING / DESIGN COMPLETE / COMPLETE / ARCHIVED`.
- [x] 0.5 Record evidence for completed work in dated status/audit documents.
- [x] 0.6 Verify actual repository files before claiming completion.
- [x] 0.7 Never silently remove completed or obsolete work; archive only after verification.
- [x] 0.8 Reconcile this checklist whenever architecture or verified evidence changes.
- [x] 0.9 Before starting a new audit, inspect the latest checklist, status register and relevant dated audits; audit only the unresolved delta.

---

# 1. MASTER ARCHITECTURE & SYSTEM GOVERNANCE

**Status: IN PROGRESS — DESIGN FOUNDATION SUBSTANTIALLY DEFINED**

- [x] 1.1 Create `docs/JANAVANI_MASTER_ARCHITECTURE.md`.
- [x] 1.2 Lock capability-first architecture.
- [x] 1.3 Lock independent channel principle.
- [x] 1.4 Lock AI/non-AI independence principle.
- [x] 1.5 Lock mesh as current SOS capability.
- [x] 1.6 Lock satellite as current SOS capability.
- [x] 1.7 Lock archive-over-delete principle.
- [x] 1.8 Create capability registry — DESIGN COMPLETE: `docs/CAPABILITY_REGISTRY.md`.
- [x] 1.9 Create core data contracts — DESIGN COMPLETE: `docs/DATA_CONTRACTS.md`.
- [x] 1.10 Create permission/consent contracts — APPLICATION SESSION LIFECYCLE IMPLEMENTED; platform-adapter verification remains open.
- [ ] 1.11 Create transport abstraction contracts.
- [ ] 1.12 Create failure/dependency matrix.
- [ ] 1.13 Create system-wide threat model.
- [ ] 1.14 Create system-wide test strategy.

---

# 2. REPOSITORY BASELINE & ARCHITECTURE RECONCILIATION

**Status: IN PROGRESS — STATIC MAPPING SUBSTANTIALLY COMPLETE; RUNTIME VERIFICATION OPEN**

- [x] 2.1 Static repository/tree inventory.
- [ ] 2.2 Live runtime entry-point verification.
- [ ] 2.3 Runtime API/service execution inventory.
- [x] 2.4 Static database/storage inventory.
- [ ] 2.5 Runtime AI integration verification.
- [x] 2.6 Static decentralized-component inventory.
- [ ] 2.7 Runtime SOS execution verification.
- [ ] 2.8 Test/CI execution evidence inventory.
- [x] 2.9 Static implementation-vs-architecture comparison.
- [x] 2.10 Preliminary static duplicate/obsolete identification.
- [ ] 2.11 Archive obsolete material only after dependency/replacement/runtime verification.
- [x] 2.12 Static architecture-gap report.

Evidence: `docs/REPOSITORY_RECONCILIATION_AUDIT_2026-08-23.md`, `docs/RUNTIME_IMPORT_DEPENDENCY_MAP_2026-08-23.md`, `docs/DEPLOYMENT_TOPOLOGY_AUDIT_2026-08-23.md` and dated status register.

---

# 3. CAPABILITY REGISTRY

**Status: DESIGN COMPLETE — IMPLEMENTATION MAPPING PENDING**

- [x] 3.1 Define capability ID convention.
- [x] 3.2 Define capability metadata schema.
- [x] 3.3 Define permission requirements.
- [x] 3.4 Define identity requirements.
- [x] 3.5 Define AI dependency flag.
- [x] 3.6 Define offline/local support flag.
- [x] 3.7 Define channel support.
- [x] 3.8 Define transport support.
- [x] 3.9 Define fallback behavior.
- [x] 3.10 Register civic-document capabilities.
- [x] 3.11 Register government-information capabilities.
- [x] 3.12 Register accountability capabilities.
- [x] 3.13 Register evidence capabilities.
- [x] 3.14 Register expert/volunteer capabilities.
- [x] 3.15 Register SOS capabilities.
- [x] 3.16 Register financial-transparency capabilities.

Remaining: capability → repository → tests → deployment → security/privacy evidence mapping.

---

# 4. CORE DATA CONTRACTS

**Status: DESIGN COMPLETE — IMPLEMENTATION/STORAGE MAPPING PENDING**

- [x] 4.1 Identity contract.
- [x] 4.2 Consent contract.
- [x] 4.3 User preference contract.
- [x] 4.4 Case/complaint contract.
- [x] 4.5 Government office contract.
- [x] 4.6 Officer/public-servant contract.
- [x] 4.7 Political representative contract.
- [x] 4.8 Scheme/benefit contract.
- [x] 4.9 Document contract.
- [x] 4.10 Address/contact contract.
- [x] 4.11 Evidence contract.
- [x] 4.12 Source/provenance contract.
- [x] 4.13 Expert review contract.
- [x] 4.14 Correction/submission contract.
- [x] 4.15 SOS packet contract.
- [x] 4.16 Government alert contract.
- [x] 4.17 Financial transaction/disclosure contract.
- [x] 4.18 Archive/retention contract.

**Control:** No database migration, destructive storage change or schema replacement is authorised solely because a contract exists.

---

# 5. IDENTITY, ACCESS & USER CONTROL

**Status: IN PROGRESS — FOUNDATION EXISTS; RUNTIME/CHANNEL VERIFICATION OPEN**

- [ ] 5.1 Optional account model.
- [ ] 5.2 Channel-specific authentication.
- [ ] 5.3 Cross-channel identity linking only with consent.
- [ ] 5.4 Role/permission system.
- [ ] 5.5 Expert permissions.
- [ ] 5.6 Volunteer permissions.
- [ ] 5.7 NGO/institution permissions.
- [ ] 5.8 Government-source verification permissions.
- [ ] 5.9 Revocation mechanism.
- [ ] 5.10 Access audit log.

# 6. MULTILINGUAL & ACCESSIBILITY

**Status: NOT STARTED**

- [ ] 6.1 English default interface language.
- [ ] 6.2 Indian-language architecture.
- [ ] 6.3 Language detection without overriding user preference.
- [ ] 6.4 Translation quality workflow.
- [ ] 6.5 Official-source vs translated/generated distinction.
- [ ] 6.6 Accessibility baseline.
- [ ] 6.7 Voice input/output where supported.
- [ ] 6.8 Low-bandwidth UX.
- [ ] 6.9 Offline UX.

# 7. OCR, COMPUTER VISION & DOCUMENT UNDERSTANDING

**Status: NOT STARTED**

- [ ] 7.1 OCR pipeline.
- [ ] 7.2 Indian-script OCR evaluation.
- [ ] 7.3 Document classification.
- [ ] 7.4 Table/form extraction.
- [ ] 7.5 Image understanding.
- [ ] 7.6 Evidence quality checks.
- [ ] 7.7 Human correction workflow.
- [ ] 7.8 Source provenance preservation.
- [ ] 7.9 Offline/local OCR where feasible.

# 8. RAG / SLM / LLM / AGENTIC AI

**Status: IN PROGRESS — SHARED AI CONTRACT/GATEWAY IMPLEMENTED; PROVIDER CONVERGENCE + RUNTIME VERIFICATION OPEN**

- [x] 8.1 AI provider abstraction — `src/ai/provider.py`.
- [x] 8.2 Local/SLM capability assessment and canonical Ollama provider conformance.
- [ ] 8.3 RAG architecture.
- [ ] 8.4 Source citation requirements.
- [ ] 8.5 Knowledge freshness policy.
- [ ] 8.6 LLM routing policy.
- [x] 8.7 Agentic AI tool permissions — shared policy/gateway foundation exists.
- [x] 8.8 Human approval gates — consequential-operation boundary exists.
- [x] 8.9 AI failure fallback — deterministic/degraded path exists for current drafting flow.
- [ ] 8.10 AI safety/evaluation suite.
- [ ] 8.11 Prompt/version registry.
- [ ] 8.12 Hallucination/error reporting.

**Immediate AI convergence finding:** concrete AI providers are now confined to `src/ai/composition.py` and provider adapters. `TranslationCapability` and `JanavaniLegalAgent` consume the provider-neutral `AIProvider` contract and canonical `AIExecutionGateway`; remaining AI work is provider registration/routing and verification evidence, not provider leakage into capabilities.

# 9. CIVIC DOCUMENT & LETTER ENGINE

**Status: IN PROGRESS — ARCHITECTURE + PARTIAL IMPLEMENTATION; VERTICAL-SLICE VERIFICATION PRIORITY**

- [ ] 9.1 Complaint drafting.
- [ ] 9.2 Grievance drafting.
- [ ] 9.3 RTI drafting.
- [ ] 9.4 Petition drafting.
- [ ] 9.5 Representation drafting.
- [ ] 9.6 Objection drafting.
- [ ] 9.7 Appeal/follow-up drafting.
- [ ] 9.8 Escalation-letter drafting.
- [ ] 9.9 Whistleblower drafting.
- [ ] 9.10 Contract drafting capability.
- [ ] 9.11 Contract review capability.
- [ ] 9.12 Full postal To address.
- [ ] 9.13 To email address.
- [ ] 9.14 Full postal CC addresses.
- [ ] 9.15 CC email addresses.
- [ ] 9.16 User address correction.
- [ ] 9.17 Address verification workflow.
- [ ] 9.18 User correction submission to Janavani.
- [ ] 9.19 Expert/source verification.
- [ ] 9.20 PDF export.
- [ ] 9.21 DOCX export.
- [ ] 9.22 Submission instructions.
- [x] 9.24 Lock non-delivery boundary: Janavani generates/downloads documents; citizen sends them.
- [x] 9.25 Move WebApp/Telegram production document payload generation off durable artifact storage into an ephemeral response path; true device-local rendering remains open.
- [ ] 9.26 Verify PDF/DOCX payload never enters durable Janavani storage, logs, telemetry or backups across every remaining compatibility/legacy path; primary WebApp/Telegram/constitutional paths are now ephemeral.
- [x] 9.27 Add end-to-end citizen-download/self-send verification evidence for the primary WebApp path; extend to Telegram and constitutional paths.
- [ ] 9.23 Draft quality review.
- [ ] 9.24 Legal-information disclaimer and qualified-professional escalation where appropriate.

# 10. USER CORRECTIONS & KNOWLEDGE CONTRIBUTION

**Status: NOT STARTED**
- [ ] 10.1 Submit correction.
- [ ] 10.2 Attach supporting evidence.
- [ ] 10.3 Compare against authoritative sources.
- [ ] 10.4 Expert review.
- [ ] 10.5 Volunteer review.
- [ ] 10.6 Institutional review.
- [ ] 10.7 Confidence/status model.
- [ ] 10.8 Accept/reject/needs-review states.
- [ ] 10.9 Contributor attribution preference.
- [ ] 10.10 Correction history.
- [ ] 10.11 Gamification safeguards.

# 11. GOVERNMENT OFFICE / OFFICER / REPRESENTATIVE ACCOUNTABILITY

**Status: NOT STARTED — PARTIAL MODULES EXIST**
- [ ] 11.1 Office directory.
- [ ] 11.2 Officer directory.
- [ ] 11.3 Department directory.
- [ ] 11.4 MP directory.
- [ ] 11.5 MLA directory.
- [ ] 11.6 Office review capability.
- [ ] 11.7 Officer review capability.
- [ ] 11.8 Public-service performance metrics.
- [ ] 11.9 Central-government evaluation.
- [ ] 11.10 State-government evaluation.
- [ ] 11.11 Complaint outcome tracking.
- [ ] 11.12 Misbehaviour report workflow.
- [ ] 11.13 Corruption complaint workflow.
- [ ] 11.14 Transfer-before-minimum-service concern workflow.
- [ ] 11.15 Department-head escalation.
- [ ] 11.16 Administrative-head escalation.
- [ ] 11.17 MP/MLA representation workflow.
- [ ] 11.18 Defamation/false-allegation safeguards.
- [ ] 11.19 Evidence requirements.
- [ ] 11.20 Right-of-response mechanism.

# 12. GOVERNMENT SCHEMES & BENEFITS INTELLIGENCE

**Status: NOT STARTED**
- [ ] 12.1 Central schemes database.
- [ ] 12.2 State schemes database.
- [ ] 12.3 Eligibility rules.
- [ ] 12.4 Required documents.
- [ ] 12.5 Application process.
- [ ] 12.6 Official-source verification.
- [ ] 12.7 Source date/version.
- [ ] 12.8 Scheme change alerts.
- [ ] 12.9 Citizen eligibility assistance.
- [ ] 12.10 Benefit discovery.
- [ ] 12.11 Multilingual explanation.

# 13. RTI / EVIDENCE / CIVIC LEGAL WORKFLOW

**Status: NOT STARTED — PARTIAL DOCUMENT/AI SUPPORT**
- [ ] 13.1 RTI drafting.
- [ ] 13.2 PIO address lookup.
- [ ] 13.3 First appeal workflow.
- [ ] 13.4 Source/citation capture.
- [ ] 13.5 Evidence package generation.
- [ ] 13.6 Evidence integrity metadata.
- [ ] 13.7 BSA-related evidence-information support where applicable.
- [ ] 13.8 Legal review safeguards.

# 14. WHISTLEBLOWER SYSTEM

**Status: NOT STARTED**
- [ ] 14.1 Secure submission.
- [ ] 14.2 Optional anonymity/pseudonymity.
- [ ] 14.3 Threat model.
- [ ] 14.4 Metadata minimisation.
- [ ] 14.5 Evidence encryption.
- [ ] 14.6 Secure case identifier.
- [ ] 14.7 Source/provenance.
- [ ] 14.8 Reviewer access control.
- [ ] 14.9 Retaliation-risk handling.
- [ ] 14.10 Escalation workflow.
- [ ] 14.11 Legal/regulatory review.

# 15. EXPERT / VOLUNTEER / NGO / INSTITUTION ECOSYSTEM

**Status: NOT STARTED**
- [ ] 15.1 Individual registration.
- [ ] 15.2 Expert registration.
- [ ] 15.3 Society/community registration.
- [ ] 15.4 NGO registration.
- [ ] 15.5 Institution registration.
- [ ] 15.6 Verification levels.
- [ ] 15.7 Domain expertise registry.
- [ ] 15.8 Review assignment.
- [ ] 15.9 Conflict-of-interest declaration.
- [ ] 15.10 Reputation/quality scoring.
- [ ] 15.11 Permission control.

# 16. JNV-CAP-SOS — PERSONAL SAFETY

**Status: ARCHITECTURE LOCKED — IMPLEMENTATION NOT VERIFIED**
- [ ] 16.1 SOS data contract.
- [ ] 16.2 SOS routing engine.
- [ ] 16.3 Trusted contacts.
- [ ] 16.4 Friend/relative notification.
- [ ] 16.5 Optional authority notification.
- [ ] 16.6 Silent SOS.
- [ ] 16.7 Temporary live location.
- [ ] 16.8 User-defined escalation.
- [ ] 16.9 I'm Safe cancellation.
- [ ] 16.10 Delivery state machine.
- [ ] 16.11 Offline queue.
- [ ] 16.12 Retry engine.
- [ ] 16.13 Emergency packet priority.
- [ ] 16.14 Cryptographic integrity.
- [ ] 16.15 Replay protection.
- [ ] 16.16 Abuse/rate limiting.
- [ ] 16.17 Emergency resilience test suite.

# 17. JNV-CAP-SOS — MESH TRANSPORT

**Status: ARCHITECTURE LOCKED — IMPLEMENTATION NOT VERIFIED**
- [ ] 17.1 Transport abstraction.
- [ ] 17.2 Reticulum adapter.
- [ ] 17.3 LoRa/RNode integration assessment.
- [ ] 17.4 Meshtastic adapter assessment.
- [ ] 17.5 Local Bluetooth/Wi-Fi transport assessment.
- [ ] 17.6 Multi-hop routing.
- [ ] 17.7 Community relay node architecture.
- [ ] 17.8 Connected gateway architecture.
- [ ] 17.9 Store-and-forward.
- [ ] 17.10 Route failover.
- [ ] 17.11 Congestion/priority handling.
- [ ] 17.12 Field testing.

# 18. JNV-CAP-SOS — SATELLITE TRANSPORT

**Status: ARCHITECTURE LOCKED — IMPLEMENTATION NOT VERIFIED**
- [ ] 18.1 Satellite adapter contract.
- [ ] 18.2 Native device satellite capability assessment.
- [ ] 18.3 Companion satellite communicator assessment.
- [ ] 18.4 Provider abstraction.
- [ ] 18.5 Community satellite gateway architecture.
- [ ] 18.6 Satellite delivery state.
- [ ] 18.7 Sky-view/availability UX.
- [ ] 18.8 India regulatory review.
- [ ] 18.9 India device/service certification review.
- [ ] 18.10 Emergency-service integration review.
- [ ] 18.11 Field testing.

# 19. GOVERNMENT EMERGENCY ALERTS

**Status: ARCHITECTURE LOCKED — IMPLEMENTATION NOT VERIFIED**
- [ ] 19.1 Opt-in/opt-out preference.
- [ ] 19.2 Location selection.
- [ ] 19.3 Severity selection.
- [ ] 19.4 Official-source authentication.
- [ ] 19.5 Alert provenance.
- [ ] 19.6 Alert expiry/update handling.
- [ ] 19.7 Multilingual rendering.
- [ ] 19.8 AI explanation separated from official alert.
- [ ] 19.9 Internet distribution.
- [ ] 19.10 Mesh distribution.
- [ ] 19.11 Satellite/community distribution where authorised.

# 20. EVIDENCE / PROVENANCE / BLOCKCHAIN / DECENTRALIZATION

**Status: ARCHITECTURE DEFINED — IMPLEMENTATION NOT VERIFIED**
- [ ] 20.1 Evidence object model.
- [ ] 20.2 Cryptographic hashing.
- [ ] 20.3 Timestamp/provenance.
- [ ] 20.4 Chain of custody metadata.
- [ ] 20.5 Archive storage.
- [ ] 20.6 Optional blockchain anchoring.
- [ ] 20.7 Blockchain-independent fallback.
- [ ] 20.8 Optional Freenet storage/distribution.
- [ ] 20.9 Decentralized transport evaluation.
- [ ] 20.10 Verification tool.

# 21. FINANCIAL TRANSPARENCY & CONTRIBUTIONS

**Status: ARCHITECTURE DEFINED — IMPLEMENTATION NOT VERIFIED**
- [ ] 21.1 Live operating expenditure dashboard.
- [ ] 21.2 Expense categories.
- [ ] 21.3 Detailed head-wise expenditure.
- [ ] 21.4 Operating reserve policy.
- [ ] 21.5 Contribution mechanism.
- [ ] 21.6 Contributor public-display controls.
- [ ] 21.7 Name-only display.
- [ ] 21.8 Name + photo display.
- [ ] 21.9 Name + photo + amount display.
- [ ] 21.10 Anonymous + amount display.
- [ ] 21.11 Full disclosure on demand subject to applicable law/privacy.
- [ ] 21.12 Public financial reporting.
- [ ] 21.13 Audit trail.
- [ ] 21.14 Restricted/unrestricted funds separation.

# 22. CHANNEL ECOSYSTEM

**Status: DESIGN — IMPLEMENTATION NOT VERIFIED**
- [ ] 22.1 Dynamic Web app.
- [ ] 22.2 Android app.
- [ ] 22.3 iOS app.
- [ ] 22.4 Telegram Bot.
- [ ] 22.5 Telegram Mini App.
- [ ] 22.6 WhatsApp integration.
- [ ] 22.7 Messenger integration.
- [ ] 22.8 Web3 DApp.
- [ ] 22.9 Channel capability parity matrix.
- [ ] 22.10 Channel-specific offline behavior.
- [ ] 22.11 Channel failure isolation.

# 23. WEB3 / DECENTRALIZED ECOSYSTEM

**Status: DESIGN — IMPLEMENTATION NOT VERIFIED**
- [ ] 23.1 DApp architecture.
- [ ] 23.2 Wallet/identity strategy.
- [ ] 23.3 Decentralized evidence verification.
- [ ] 23.4 Optional blockchain anchoring.
- [ ] 23.5 Decentralized storage evaluation.
- [ ] 23.6 Freenet integration evaluation.
- [ ] 23.7 Governance safeguards.
- [ ] 23.8 Web3-independent core fallback.

# 24. SECURITY / PRIVACY / TRUST

**Status: NOT STARTED — PARTIAL CONTROLS EXIST**
- [ ] 24.1 Threat model.
- [ ] 24.2 Privacy model.
- [ ] 24.3 Data minimisation.
- [ ] 24.4 Encryption at rest.
- [ ] 24.5 Encryption in transit.
- [ ] 24.6 Key management.
- [ ] 24.7 Access audit.
- [ ] 24.8 Abuse prevention.
- [ ] 24.9 Account recovery.
- [ ] 24.10 Whistleblower threat model.
- [ ] 24.11 SOS threat model.
- [ ] 24.12 AI safety model.
- [ ] 24.13 Supply-chain security.

# 25. TESTING & QUALITY ASSURANCE

**Status: NOT STARTED — TEST ASSETS EXIST; EXECUTION EVIDENCE PENDING**
- [ ] 25.1 Unit tests.
- [ ] 25.2 Integration tests.
- [ ] 25.3 End-to-end tests.
- [ ] 25.4 Offline tests.
- [ ] 25.5 Failure-injection tests.
- [ ] 25.6 AI-provider failure tests.
- [ ] 25.7 Database failure tests.
- [ ] 25.8 Messaging-channel failure tests.
- [ ] 25.9 Mesh failure tests.
- [ ] 25.10 Satellite failure tests.
- [ ] 25.11 Blockchain/Freenet failure tests.
- [ ] 25.12 Security testing.
- [ ] 25.13 Privacy testing.
- [ ] 25.14 Accessibility testing.
- [ ] 25.15 Multilingual testing.
- [ ] 25.16 Disaster/resilience testing.
- [ ] 25.17 Human expert acceptance testing.

# 26. DOCUMENTATION & OPERATIONS

**Status: IN PROGRESS — CANONICAL FOUNDATION EXISTS**
- [x] 26.1 Master architecture document.
- [x] 26.2 Master task checklist.
- [x] 26.3 Capability registry — DESIGN COMPLETE.
- [x] 26.4 Data contracts — DESIGN COMPLETE.
- [ ] 26.5 API documentation.
- [ ] 26.6 Deployment documentation.
- [ ] 26.7 Security documentation.
- [ ] 26.8 Privacy documentation.
- [ ] 26.9 Disaster recovery documentation.
- [ ] 26.10 Incident response documentation.
- [ ] 26.11 Contribution governance.
- [ ] 26.12 Archive index.

# 27. ARCHIVE & RECORD MANAGEMENT

**Status: POLICY LOCKED — IMPLEMENTATION NOT STARTED**
- [ ] 27.1 Archive policy.
- [ ] 27.2 Archive directory structure.
- [ ] 27.3 Deprecated-version index.
- [ ] 27.4 Migration records.
- [ ] 27.5 Retention periods by data class.
- [ ] 27.6 Legal hold mechanism where required.
- [ ] 27.7 Privacy-driven deletion mechanism where required.
- [ ] 27.8 Archive integrity verification.

---

# 28. MASTER EXECUTION QUEUE

**Queue control rule:** Execute only unresolved items. Do not repeat an audit already evidenced in the latest status/audit records.

## M2 — REPOSITORY RUNTIME / DEPENDENCY RECONCILIATION

- [x] M2-A Static repository/tree/runtime-import/deployment mapping substantially completed.
- [x] M2-C Storage reconnaissance completed; ownership decisions remain open.
- [ ] M2-B Capability → Repository → Test → Deployment Map.
- [ ] M2-C Storage Ownership Map — decision/verification layer.
- [ ] M2-D Runtime Execution Verification.

## P0 — CURRENT CONVERGENCE GATE (2026-09-19)

Architectural decision: Janavani owns the capability; PostgreSQL is the relational standard; Supabase is not required by runtime, build, CI, configuration or startup. Historical Supabase artifacts remain in archive/legacy/ only.

- [x] P0.1 Active Supabase implementation files removed from runtime graph and preserved in archive.
- [x] P0.2 Supabase package removed from requirements.txt and pyproject.toml.
- [x] P0.3 Supabase runtime configuration removed from src/core/config.py and .env.example.
- [x] P0.4 Civic Case provider selection reduced to memory / postgres.
- [x] P0.5 Sweep active imports/build/configuration/tests and move canonical SQL migrations to provider-neutral db/migrations/. Historical Supabase references remain only in dated evidence/archive; deployment/startup verification remains open.
- [ ] P0.6 Run canonical PostgreSQL conformance/security gate and record exact CI evidence.

### PostgreSQL conformance/security gate

- [x] P0.6a Atomic Case + event/reference transaction boundary exists.
- [x] P0.6b Rollback test exists.
- [x] P0.6c Stale-version concurrency rejection test exists.
- [x] P0.6d Submission/Case exact replay/idempotency integration test exists.
- [ ] P0.6e Cross-user negative authorization tests execute against real PostgreSQL.
- [ ] P0.6f PostgreSQL RLS policies are implemented and negative-tested; candidate policy now explicitly FORCEs RLS on protected tables.
- [ ] P0.6g Restart durability / outage / recovery evidence is executed.
- [ ] P0.6h Backup/restore evidence is executed.

## Immediate unresolved sequence

1. P0.6 PostgreSQL conformance/security gate: execute real cross-user authorization + candidate RLS tests; keep RLS unactivated until evidence passes.
2. Verify canonical Web/API runtime and independent surface startup evidence.
4. P0.6g/P0.6h restart, outage/recovery and backup/restore evidence.
5. M2-B Capability → Repository → Test → Deployment Map.
6. M2-C Storage Ownership decision/verification layer.
7. Only then approve targeted consolidation/archive candidates.


1. P0.6 PostgreSQL conformance/security gate: execute real cross-user authorization + candidate RLS tests; keep RLS unactivated until evidence passes.
2. P0.6g/P0.6h restart, outage/recovery and backup/restore evidence.
3. M2-D Runtime Execution Verification: canonical Web/API, CI and independent surface startup evidence.
4. M2-B Capability → Repository → Test → Deployment Map.
5. M2-C Storage Ownership decision/verification layer.
6. Only then approve targeted consolidation/archive candidates.

## Ecosystem construction sequence after reconciliation

5. Identity/permission foundations.
6. Evidence/provenance foundations.
7. Canonical document engine.
8. Government information/source layer.
9. Core civic capabilities.
10. Accountability/knowledge contribution.
11. SOS + resilient transport.
12. Distributed/Web3 capabilities.
13. Full channel integrations and parity verification.
14. System-wide testing, security, privacy, resilience and operational hardening.

---

# 29. COMPLETION GATE

A master task may move to `COMPLETE` only when applicable evidence shows:

- [ ] Implementation exists.
- [ ] Repository file(s) verified.
- [ ] Tests pass.
- [ ] Failure behavior tested.
- [ ] Security/privacy requirements checked.
- [ ] User workflow verified.
- [ ] Relevant expert/source review completed.
- [ ] Documentation updated.
- [ ] Commit/PR evidence recorded.
- [ ] No unresolved critical dependency remains.

For design-only work, use `DESIGN COMPLETE` and record:

- design document exists;
- contract/metadata is defined;
- dependencies/open questions are recorded;
- implementation is explicitly not implied.

---

# 30. ARCHIVE CONTROL

No archive operation is authorised by this checklist merely because a file is old, duplicated, experimental or superseded-looking.

Archive requires:

1. no active dependency;
2. no required runtime path;
3. no irreplaceable data;
4. replacement exists where required;
5. tests pass after deprecation/removal where applicable;
6. historical value is preserved;
7. archive location and reason are recorded.

---

# 31. CHANGE LOG

| Date | Change | Evidence |
|---|---|---|
| 2026-08-23 | Master architecture locked | `docs/JANAVANI_MASTER_ARCHITECTURE.md` |
| 2026-08-23 | Capability registry created — design complete | `docs/CAPABILITY_REGISTRY.md` + status register |
| 2026-08-23 | Core data contracts created — design complete | `docs/DATA_CONTRACTS.md` + status register |
| 2026-08-23 | Static repository reconciliation substantially completed | dated reconciliation/runtime audits |
| 2026-08-23 | Storage reconnaissance completed | `docs/STORAGE_OWNERSHIP_MAP_2026-08-23.md` / storage evidence |
| 2026-08-23 | Ecosystem scope explicitly locked as NOT MVP | `docs/JANAVANI_ECOSYSTEM_CHARTER.md` + documentation correction record |
| 2026-09-19 | PostgreSQL became the canonical relational standard; active Supabase runtime/build dependency removed and historical evidence archived | `docs/audits/POSTGRESQL_STANDARD_SUPABASE_CONVERGENCE_2026-09-19.md` |
| 2026-09-20 | CI supply-chain hardening: CodeQL, OpenSSF Scorecard, pinned action baselines, SBOM and build/SBOM attestations | `.github/workflows/security-ci.yml`, `.github/workflows/docker-publish.yml` |
| 2026-09-20 | PostgreSQL RLS integration gate expanded with non-BYPASSRLS roles, delegation expiry/revocation, DELETE denial, and transaction-local principal context isolation | `tests/test_candidate_rls_authorization_integration.py` |
| 2026-09-20 | Candidate RLS hardened with FORCE ROW LEVEL SECURITY on protected tables; production activation remains blocked pending real-PostgreSQL evidence | `db/migrations/CANDIDATE_20260919_rls_authorization.sql` |
| 2026-09-20 | PostgreSQL security gate prioritized ahead of broader capability mapping | Current master execution queue |
| 2026-09-22 | Purpose-bound capability session lifecycle implemented as shared ecosystem infrastructure; platform-specific permission/revocation verification remains open | `src/access/capability_session.py`, `tests/test_capability_session.py`, `docs/architecture/CAPABILITY_SESSION_CONTRACT.md` |
| 2026-10-05 | AI provider dependency boundary centralized: concrete OpenRouter/Hugging Face providers are composed only in `src/ai/composition.py`; Translation and legal drafting consume provider-neutral contracts | `src/ai/composition.py`, `src/capabilities/translation.py`, `src/services/legal_agent.py` |
| 2026-08-23 | Checklist reconciled against verified status register | `docs/MASTER_TASK_CHECKLIST_RECONCILIATION_2026-08-23.md` |

---

# MASTER RULE

> **Nothing is considered finished because it was discussed. Nothing is considered finished because code was written. Design completion is not implementation completion. A Janavani capability is finished only when its implementation, dependencies, failure modes, verification, documentation, security/privacy requirements and evidence are all satisfied.**

**END — MASTER TASK CHECKLIST**


# 32. EXECUTION RESET — 2026-10-07

## Branch governance

- [x] Exactly nine active branches verified.
- [x] `main` remains canonical default branch.
- [x] No tenth feature branch authorized.
- [x] Useful branch work must be verified before integration/retirement.
- [x] Branch deletion is not required now because the repository already satisfies the nine-branch target.

## Programming audit

- [x] Shared capability boundary verified.
- [x] Shared surface composition verified.
- [x] Web adapter boundary verified.
- [x] Telegram adapter/bootstrap boundary verified.
- [x] Cross-surface Case contract tests identified.
- [x] Responsibility split rule reaffirmed: split only at real architectural boundaries.
- [ ] PostgreSQL cross-user authorization/RLS evidence on real PostgreSQL.
- [ ] Restart/outage/recovery evidence.
- [ ] Backup/restore evidence.
- [ ] Canonical Web/API runtime evidence.
- [ ] Independent Telegram runtime evidence.

## Build priority

### P1 — Shared civic-action vertical slice

- [x] Case capability shared by Web and Telegram composition.
- [x] Authority capability shared by Web and Telegram composition.
- [x] Evidence capability shared by Web and Telegram composition.
- [x] Document review/drafting boundaries exist.
- [x] Consent capability exists in the shared graph.
- [ ] Complete runtime-verified issue → Case → authority → evidence → document → review → consent → submission-preparation → tracking flow on Web.
- [ ] Complete the same flow on Telegram without duplicating business logic.
- [ ] Cross-surface continuation verified with real persistence and identity policy.

### P2 — Surface parity

- [ ] WebApp and Telegram use the same canonical lifecycle and capability contracts in deployed environments.
- [ ] Failure of either surface leaves the other operational.
- [ ] Runtime/provider configuration is independently verifiable per surface.

### P3 — Ecosystem expansion after P1/P2 gates

- [ ] Telegram Mini App.
- [ ] WhatsApp/Messenger adapters.
- [ ] Android/iOS surfaces.
- [ ] DApp/Web3 capabilities where justified.
- [ ] Expanded AI/Agentic AI capabilities.
- [ ] Resilient/decentralized transports.

## Architectural split rule

Split code only when the split creates an independent boundary of change ownership, trust/security, persistence/provider dependency, independent reuse, independently testable lifecycle/state, or external transport/provider dependency. Preserve cohesive code when splitting would duplicate orchestration or weaken invariants.

## Audit evidence

- docs/90-audits/2026-10-07-quick-programming-audit-and-execution-reset.md


# 33. ENGINEERING PROOF CYCLE — 2026-10-08

## Current verified state

- [x] Exactly nine active branches verified on GitHub.
- [x] No tenth branch created.
- [x] Current main proof-cycle decision record committed: `docs/90-audits/2026-10-08-engineering-proof-cycle-reset.md`.
- [x] Current Vercel status for proof-cycle commit `fe64478b5cb327f4140672a10ee313e94bf1bdef` is SUCCESS.
- [ ] Fresh GitHub Actions evidence for that commit.
- [ ] Real PostgreSQL production-style recovery evidence.
- [ ] Backup/restore evidence.
- [ ] Independent deployed Web/API runtime evidence.
- [ ] Independent deployed Telegram runtime evidence.

## Branch disposition rule

No branch is deleted merely because it is old or divergent. The repository already satisfies the exact-nine invariant. Divergent branches must be selectively mined for still-valid unique work, verified against current contracts, and only then retired when safe branch-deletion capability and evidence are available.

## Proof-cycle architecture freeze

No new universal orchestration layer or duplicate capability implementation is authorized during this cycle.

Split only when there is an independent boundary of:
- change ownership;
- trust/security;
- persistence;
- provider dependency;
- independent reuse;
- independently testable lifecycle/state;
- external transport/provider dependency.

Preserve cohesion when splitting would duplicate orchestration, fragment invariants, or create competing sources of truth.

## Evidence gate order

1. Canonical correctness: Web vertical slice, Web/Telegram shared capability contract, Python/Rust parity, transaction/concurrency.
2. PostgreSQL: cross-user RLS isolation, authorization denial, rollback/atomicity, restart/recovery, backup/restore.
3. Runtime independence: Web/API and Telegram startup, health, provider configuration and failure isolation.
4. Security/privacy: authorization, consent, expiry/revocation, content persistence boundary, redaction and non-durable document artifacts.

## Release rule

Green static analysis or CI alone is not production certification. Production readiness requires runtime/deployment evidence for every applicable gate above.



# 34. ENGINEERING PROOF CYCLE — 2026-12-29

## Exact candidate and repository governance

- [x] Exactly eight physical active branches verified on GitHub.
- [x] `main` remains the default integration branch.
- [x] Candidate integration PR #226 remains open and Draft; no merge or branch consolidation was performed.
- [x] Candidate head verified: `147011a8b690e76f8b6b540e1924f2311761af2c`.
- [x] Two narrowly scoped commits added to the existing sanctioned candidate branch:
  - `a5409ccc3d522180b79662732825cfcaba35b83e` — register the contract-terms conversation state and add routing coverage.
  - `147011a8b690e76f8b6b540e1924f2311761af2c` — align the regression test import with the registry's runtime module path.
- [x] No new branches, architecture layers, or production configuration changes created in this cycle.

## Exact-head verification

- [x] GitHub CI passed for the candidate head: Python Lint & Test, Rust Compilation & Clippy, and branch-budget.
- [x] Preview deployment acceptance passed for the same candidate head.
- [x] Preview acceptance verified the WebApp, Dynamic Web and API deployed revision before exercising the synthetic draft journey.
- [x] Telegram webhook contract, encrypted inbox, deduplication/retry and crash/replay acceptance passed.
- [x] Contract drafting now routes `WAITING_FOR_CIVIC_DRAFT_CONDITIONS` to the existing civic-draft text handler; contract flow coverage collects jurisdiction and requested terms.
- [x] Civic draft text updates are rejected in non-private chats before transient draft state is read or changed.
- [x] Artifact provider composition maps the public `JANAVANI_ARTIFACT_REPOSITORY_PROVIDER` deployment key to the canonical `document_artifact` domain.
- [x] Preview acceptance is bound to the expected candidate SHA for the API, WebApp and Dynamic Web.

## Review disposition

- [x] Four code/workflow review threads resolved after implementation and exact-head verification.
- [ ] One production persistence/deployment thread remains intentionally open.
- [ ] Independent maintainer approval has not been recorded; PR #226 remains Draft.

## Release blockers — not implied complete by preview CI

- [ ] The connected Render workspace has no managed PostgreSQL or Key Value/Redis instances.
- [ ] Production Render service `JanaVani` still tracks `main` at `ff3600670065bd5af6008a6edaab22bf20fb9392`; its observed environment-key set contains only `SUPABASE_URL` and `SUPABASE_ANON_KEY`. The candidate production manifest has not been synced to this service.
- [ ] Production database, least-privilege roles, RLS/migrations, Redis replay store, S3 bucket/credentials, trusted identity gateway and operational recovery controls remain to be provisioned and verified.
- [ ] Railway's Telegram webhook service remains on the older `chore/ecosystem-shared-capability-infrastructure` branch and its latest deployment is SLEEPING. No polling runtime is authorised.
- [ ] The passing preview journey is a synthetic, transient draft preview; it does not establish the complete authenticated, durable Case lifecycle, real citizen data handling, external submission, or production Telegram availability.
- [ ] Multilingual implementation remains not started as a product capability: existing translation infrastructure is present, but language packs, locale-aware templates, language preference, RTL/rendering and first-wave language acceptance are not complete.

## Next proof order

1. Establish approved durable PostgreSQL, roles/RLS, migration and recovery evidence; configure Redis replay, S3 and trusted identity integration before production Case acceptance.
2. Prove authenticated Case creation → evidence → drafting → review → purpose-specific consent → artifact generation → citizen-controlled download, with persistence across process restart and user isolation.
3. Bring Telegram webhook onto the verified candidate only after its production secrets, encrypted inbox database and independent runtime/health checks are configured; prove Web/Telegram Case continuity and failure isolation.
4. After those gates, ship the phased language foundation and first-wave locales without fragmenting the drafting capability.

**Status: candidate preview proof improved; production release is NOT READY.**



## 0H. TELEGRAM INBOX WORKER RECOVERY — EXACT-HEAD ACCEPTANCE — 02 JANUARY 2027

**Scope:** A narrowly bounded reliability correction to the existing webhook lifecycle. No new runtime surface, transport, database table, provider, abstraction layer or feature branch.

### Verified defect and correction
- Prior behaviour marked webhook readiness false when the long-running Telegram inbox worker unexpectedly exited, but did not restart that worker in-process. The durable inbox could retain accepted updates without a live consumer until the service itself restarted.
- Updated the existing `src/web/telegram_webhook_lifecycle.py` to supervise the existing `run_inbox_worker` task.
- The supervisor restarts an unexpectedly exited worker using the existing bounded retry constants; delay increases to the existing 30-second ceiling and resets after a sustained run.
- Readiness remains false during retry backoff and becomes true only while the child worker is running.
- Shutdown cancels the supervisor and child worker cleanly. Logs record the exception type only, not exception text, payloads, connection strings or secrets.
- Webhook setup remains the sole Bot API ingress. Existing `drop_pending_updates=False` is preserved. No call to Telegram `getUpdates` or `run_polling` was introduced.
- Updated the existing `tests/test_telegram_webhook_runtime.py` with recovery, readiness and cancellation regression coverage.
- Files changed by this correction: two existing source/test files. No new files were created.

### Exact code-bearing candidate and workflow evidence
- Exact code-bearing head: `adbcf86a597a1131dc15609b096d24d401d29eea`.
- PR #226 remains OPEN / DRAFT / UNMERGED, base `main`, 572 commits, 221 changed files.
- Physical repository refs re-queried: exactly eight approved branch roles; no branch was created, deleted, force-moved or merged.
- Push CI: **PASS** — Python Lint & Test, Rust Compilation & Clippy, branch-budget.
- Exact canonical suite: **757 passed, 7 warnings**. The new `test_inbox_worker_supervisor_restarts_after_unexpected_exit` and `test_unexpected_supervisor_exit_marks_runtime_unready` both passed.
- Python CI also completed the ephemeral PostgreSQL RLS isolation, backup/restore and restart-durability gates. These are CI-owned disposable database tests, not proof that the live Supabase project is repaired.
- Push Preview Deployment Acceptance: **PASS**, including webhook contract, encrypted inbox/replay and deployed API/WebApp/Dynamic Web candidate acceptance.
- PR CI: **PASS** — Python Lint & Test, Rust Compilation & Clippy, branch-budget.
- PR Preview Deployment Acceptance, Security CI, Architecture Guard, Dependency Review, Docker and Decentralized Capability Verification: **PASS**.
- All five PR #226 inline review threads are resolved; independent APPROVED reviews remain zero. Keep PR #226 Draft.

### Live infrastructure recheck — read-only
- Render production service `JanaVani` continues to track `main`; no managed Render PostgreSQL or Key Value instance was found in the workspace. The three candidate surfaces remain preview services.
- Railway production still contains the two existing Telegram services. `janavani-telegram-webhook` tracks `chore/ecosystem-shared-capability-infrastructure`; `telegram-bot` tracks `main`. Both latest deployments are **SLEEPING**. No Railway volume, bucket or pending configuration patch was present.
- No Render deploy/Blueprint sync, Railway source switch/restart/wake, Telegram webhook registration, polling activation, DB migration, ACL/RLS change, secret update or paid resource provisioning occurred.

### Live Supabase security and migration gate — read-only
- Janavani Supabase project `sysiblufgixbqqsdbywn` is ACTIVE_HEALTHY, PostgreSQL 17.6.1.155, ap-south-1.
- The live migration ledger still contains ten applied migrations (through `20261026093756`).
- In `public`, the 11 Janavani application tables remain RLS-disabled with zero policies. A direct effective-privilege query found no ordinary SELECT/INSERT/UPDATE/DELETE privileges for `anon` or `authenticated` on these 11 tables. Do **not** describe this as proof of public CRUD/data disclosure.
- `external_identity_pairings` still carries unnecessary effective `TRUNCATE`, `REFERENCES` and `TRIGGER` privileges for `anon` and `service_role`; this is a concrete ACL issue requiring a reviewed forward-only migration.
- Current row counts, without selecting content: 31 `telegram_update_inbox` receipts; zero rows in the other ten application tables.
- Wider non-system schema inventory found additional RLS-disabled Supabase-managed `auth`, `realtime`, `vault` and migration metadata tables. Most of those showed no ordinary anon/authenticated CRUD in the effective-privilege probe. Do not blindly enable RLS on Supabase-managed internal tables; resolve ownership, API exposure and grants before any action.
- The checked-in candidate `CANDIDATE_20260919_rls_authorization.sql` is **not safe to apply unchanged**: it references tables absent from the live schema (`evidence_objects`, `document_artifacts`, `civic_case_audit`), names an identity role that differs from the live `janavani_identity_link_runtime`, and does not cover `telegram_update_inbox` or `external_identity_pairings`.
- No SQL, RLS, ACL, role, schema, migration ledger or data change was performed.

### Remaining P0 release gates
1. **Trusted identity in deployed runtime:** actual upstream assertion issuer, signing keys/rotation, shared Redis replay/session store, cross-instance restart and expiry/revocation.
2. **Database authorization:** recover the two missing applied migration sources, verify the real LOGIN/NOLOGIN runtime role graph and transaction-local principal binding; design table-specific RLS and default privileges; test owner A/owner B/anonymous/delegate using isolated staging and non-owner NOBYPASSRLS roles. Do not apply the existing candidate file.
3. **Citizen content safety/recovery:** canonical contract remains device-first and forbids a general Janavani repository of raw personal/sensitive citizen content. Current IndexedDB draft vault is not encrypted by Janavani; account scope is only a namespace. Resolve a threat-modelled device encryption, export/recovery and shared-device/logout policy without storing the key beside ciphertext or inventing an unapproved server-side personal-data vault.
4. **Case-bound review recovery:** temporary server review/draft providers can be lost on restart. Define an explicit device-local continuation/recovery model consistent with the no-personal-data-repository contract, then test browser reopen, expiry, restart and user isolation.
5. **Citizen-controlled delivery:** prove no reachable authority-side delivery transport in current mode; preparation consent, review, exact revision approval and citizen download remain separate states.
6. **Telegram production acceptance:** worker supervision is now code/test-verified in candidate CI, but production Railway is still sleeping on the divergent infrastructure branch. Before any cutover, prove the deployed SHA, webhook secret/config, durable inbox DB/encryption, crash/replay, retry/dead-letter, bounded shutdown, cold start and Telegram↔WebApp continuity on one selected host only.
7. **Release governance:** active `main` ruleset ID `25706799` still requires zero approving reviews and does not dismiss stale approvals, require last-push approval or resolved threads, or enforce strict status-check freshness. Repository administration must correct this gap. The connected GitHub tool supports reading, not updating, this ruleset.

### Next two actions
1. Work through the identity/ACL/RLS and device-local content-recovery contracts in isolated staging; recover applied migration provenance and produce a table-by-table access matrix before generating any SQL.
2. Keep the current worker-recovery fix in PR #226 Draft, obtain independent review and separately certify the production webhook runtime before considering any cutover.

**Status: exact-head candidate CI and preview acceptance PASS; live production readiness remains NOT READY.**
