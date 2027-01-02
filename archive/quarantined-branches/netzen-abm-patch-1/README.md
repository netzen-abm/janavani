# Quarantined branch: netzen-abm-patch-1

- Original branch head: `a65301a500a7b75fcf2794209fe86ef35f1d8aa4`
- Original parent: `ff3600670065bd5af6008a6edaab22bf20fb9392` (`main`)
- Original commit message: `Add GitHub Actions workflow for Neon branch management`
- Original file: `.github/workflows/neon_workflow.yml`
- Original blob SHA: `d542f8e5a36300cd874db3edc59efecf47a758f2`
- Observed branch delta: one commit, one added workflow file, zero commits behind `main`.
- PR association: none found in the repository PR inventory at review time.
- Pull-request workflow runs for the commit: none returned by GitHub Actions at review time.

## Disposition

The workflow is retained here as a disabled archive copy. It is not part of the active workflow directory and is not a production dependency. It references Neon project variables/secrets and can create/delete temporary Neon branches on PR events; this repository's selected database platform is Supabase, so the workflow is not approved for activation without a separate architecture and cost review.

The original branch ref is still present because the available GitHub connector exposes no branch-delete operation. Delete that ref through GitHub's branch UI after verifying this archive commit is present. Do not merge the workflow into `main` or another active branch.
