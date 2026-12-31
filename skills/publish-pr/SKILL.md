---
name: publish-pr
description: "Shared primitive: Sync worktree with latest main, check intent alignment, push the worktree branch, and open or update a Pull Request against main via gh."
---

# Publish PR

1. **Verify Clean & Sync `main`**: Inside `worktree_path`, run `yoke-ctl worktree --repo <worktree_path> verify-clean`, then `yoke-ctl worktree --repo <worktree_path> sync-main` to pull latest `main`, check for updates, and rebase onto `main` if `main` moved. Confirm `ahead_count >= 1`.
2. **Intent & Alignment Check (when `updated: true`)**:
   - Inspect the intent behind newly merged commits (`git -C <worktree_path> log --stat <old_base_sha>..<new_base_sha>` and relevant diffs, `GLOSSARY.md`, `docs/adr/`, or specs).
   - If rebase conflicted (`conflict: true`) or merged changes relate to the worktree's changes (overlapping domain concepts, seams, contracts, ADRs, conventions, or UX — not only textual conflicts), **do not publish the original scope**. Summarize the merged changes' intent and how they relate, propose alignment updates (2–3 options + **Preferred** rationale), and pause for confirmation (switching to `mode: interactive` if in `mode: autonomous`, keeping `worktree_path` intact). Route approved updates explicitly:
     - **Scope, spec, seams, or ADRs changed**: backtrack to `refine` (invalidate only affected downstream artifacts in `sprint-state.md`).
     - **Spec and seams unchanged (or standalone / `/bug`)**: return to `implement-slices` (multi-slice) or delegate via `implement-unit` in a fresh-context `self` subagent (never inline).
     - After updates land, re-run `review` → `pr-description` → `publish-pr`.
   - If unrelated and rebased cleanly, re-verify DoD checks on the rebased `HEAD` and refresh any `HEAD`-pinned `yoke-ctl pr-image-url` links in the PR body before pushing.
3. **Confirm & Push**: In `mode: interactive`, show branch, target (`main`), title, and body and confirm before pushing. Proceed automatically in `mode: autonomous` when no alignment pause triggered. Push `git -C <worktree_path> push -u origin <branch>` (or `--force-with-lease origin <branch>` after a rebase on an already-pushed branch). Never push to `main`.
4. **Validate & Open/Update PR**: Run `yoke-ctl validate-pr-body --repo <worktree_path>` on the body, then open from `worktree_path` via `gh pr create --base main --title "<title>" --body "<body>"` (append `Closes #<issue>` / `## Assumptions & Tradeoffs` if needed) or `gh pr edit`. Never merge.
5. **Checkpoint**: Record `pr_number`, `pr_url`, and updated `base_sha` in `sprint-state.md` and keep `worktree_path` intact for follow-ups.

**Output**: PR URL, worktree path, branch name, and head commit SHA.
