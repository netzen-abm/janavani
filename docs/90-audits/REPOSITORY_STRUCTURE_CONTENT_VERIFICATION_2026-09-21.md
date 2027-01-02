# Repository Structural Convergence Audit — 2026-09-21

## Scope

This audit was performed against the `main` tree before structural changes. The objective was to verify file content and references before moving or retiring any programming files.

## Verified decisions

| Area | Evidence-based disposition |
|---|---|
| `janavani_v2/` | Historical/parallel generation. Files were inspected before archival. No canonical runtime adoption was found. Archived under `archive/generations/janavani_v2/`. |
| `janavani_v3/` | Historical/experimental generation. Files were inspected before archival. No canonical runtime adoption was found. Archived under `archive/generations/janavani_v3/`. |
| `src/domain/*.py` | All inspected files were empty placeholders. Quarantined under `archive/legacy/quarantined/src/domain/`. |
| `src/models/*.py` | All inspected files were empty placeholders. Quarantined under `archive/legacy/quarantined/src/models/`. |
| `src/engine/` | All five files were inspected. The engine was either explicitly reserved/post-MVP or orphaned from active imports. Quarantined under `archive/legacy/quarantined/src/engine/`. |
| `src/workflow/` | Both files were inspected. They form an older workflow abstraction and were not referenced by the active canonical runtime. Quarantined under `archive/legacy/quarantined/src/workflow/`. |
| `src/web_mvp/` | **Retained.** A current test imports `src.web_mvp.services.api_client.JanavaniWebAPIClient`; the adapter targets the canonical API and verified identity assertion. |
| `src/services/` | **Not bulk-moved.** It is mixed: active compatibility adapters, fail-closed tombstones, and transitional implementations coexist. Each requires individual consumer migration evidence. |
| Root deployment/configuration | **Not rearranged yet.** Runtime/deployment ownership needs verification before movement. |

## Structural principle

Canonical direction:

    Surface Adapter
        ↓
    ProviderComposition
        ↓
    Canonical Capability
        ↓
    Domain / Security / Consent
        ↓
    Provider / Repository
        ↓
    Unit of Work / External Boundary

Historical generations are evidence sources, not competing runtimes.

## Archive-first rule

No verified historical implementation was destroyed. V2/V3 generations were first copied into the archive tree and then removed from their root locations. Empty/orphaned placeholder modules were moved to a quarantine archive rather than deleted.

## Verification note

The GitHub tree after the operation confirms:
- `janavani_v2/` root path is absent.
- `janavani_v3/` root path is absent.
- `archive/generations/janavani_v2/` exists.
- `archive/generations/janavani_v3/` exists.
- quarantined placeholder modules exist under `archive/legacy/quarantined/`.

Search results can retain historical/indexed references temporarily; those are documentation/history references and must be updated during documentation convergence.

## Next structural gate

Do not bulk-move `src/services/`, `src/web/`, deployment files, or documentation until their active consumers and ownership are individually verified.

## Security boundary extraction from historical branch

The security/auth-boundary-hardening branch was reviewed at file-content level before extraction. Its duplicate authorization-policy implementation was not adopted because src/access/authorization.py and related canonical access modules already provide the active authorization kernel. The following narrowly scoped, provider-neutral controls were not present on main and were therefore reimplemented under canonical ownership:

- src/identity/session.py — opaque bearer session lifecycle; only token hashes are retained.
- src/core/interface_credentials.py — runtime-only service/interface credentials.
- src/security/abuse_control.py — bounded capability-scoped abuse/rate control.
- src/security/input_policy.py — explicit shared input bounds.

Dedicated negative/positive tests were added for each boundary. This is selective migration, not a branch merge, and avoids creating a second authorization system.

## Case-migration convergence

`src/services/case_migration.py` was inspected before retirement. Its callers had already migrated away: repository search found no active caller of `session_to_civic_case` or `persist_generated_complaint`; the remaining `record_submission_consent` reference is superseded by the canonical `ConsentCapability` path used by the Telegram consent step. The legacy implementation and its test were preserved under `archive/legacy/services/` and `archive/legacy/tests/` before the active files were removed. The active runtime therefore no longer owns Case lifecycle or consent through the legacy service layer.

`src/services/emergency_sos.py` remains retained because current executable tests still import it and the SOS migration matrix identifies cache deletion, token revocation and Nostr notification as separate unresolved ownership decisions. It is not safe to retire yet.


## WebApp naming convergence — 2026-09-22

`src/webapp/` is now the canonical first-class WebApp package. Active test, dependency-installation and Docker startup references have been migrated from `src/web_mvp/` to `src/webapp/`. The old package remains pending final archive/delete only after a complete repository-wide reference sweep. Historical audit language that described `web_mvp` as retained because of its active test dependency is now stale and must be treated as historical evidence, not current ownership.


## Current correction — 2026-12-31

This document records the September 2026 state and is intentionally not rewritten. Its original `src/web_mvp/` retention decision was accurate at that time. The current convergence candidate was later rescanned: no active file or runtime consumer remains under `src/web_mvp/`.

The two remaining files were copied to `archive/legacy/web_mvp/` with a dated manifest before removal. Current ownership is `src/web/` (canonical API and HTTP adapters), `src/dynamic_web/` (public pathway experience), and `src/webapp/` (authenticated citizen workspace). `src/web_dioxus/` remains a separate Rust/Dioxus client track and is not declared as a Render production service in the candidate deployment manifest.

Five zero-byte test placeholders were archived in `archive/legacy/empty-test-placeholders/README.md` and removed from active test discovery. Three other empty files remain intentionally pending role-based review: `database/complaints.jsonl`, `src/conversation/steps/__init__.py` and `tests/__init__.py`.

These changes were made on the existing `feat/canonical-civic-action-vertical-slice` branch; no dated September finding above has been rewritten.
