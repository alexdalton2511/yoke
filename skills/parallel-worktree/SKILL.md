---
name: parallel-worktree
description: "Shared primitive: Spawn temporary git worktrees for parallel agents, cherry-pick commits back onto the feature branch, and clean up worktrees and branches."
---

# Parallel Worktree

Manage temporary git worktrees for parallel subagents while keeping all delivered commits linear on the active feature branch.

## Inputs & Context

- Active non-`main` feature/fix branch (`<branch>`) with a clean working tree.
- Parallel unit ID(s) (`<unit-id>`, e.g., slice or review-batch ID) and `<fork-sha>` (feature branch `HEAD` at wave start).

## Operations

### 1. Spawn
- Confirm current branch is not `main` and the working tree is clean (commit pending docs/specs first if needed).
- Record `<fork-sha>` (`git rev-parse HEAD`).
- For each parallel `<unit-id>`, create a worktree on a non-conflicting sibling branch (never `<branch>/<unit-id>`):
  `git worktree add .worktrees/<unit-id> -b <branch>-wt-<unit-id> HEAD`
- Pass `worktree_path: .worktrees/<unit-id>` and `<branch>-wt-<unit-id>` in the subagent's Unit Context Pack (`workspace: "inherit"`).

### 2. Integrate
- Once parallel subagents finish with green commits, pull each worktree's commits onto `<branch>` in deterministic order:
  `git cherry-pick <fork-sha>..<branch>-wt-<unit-id>`
- Resolve any integration conflicts on `<branch>`, run **Cleanup**, and re-run verification (tests, typecheck, lint/build) on `<branch>` before unblocking dependents or advancing phases.

### 3. Cleanup (Success, Failure, or Standalone)
- Scope cleanup strictly to temporary parallel worktrees (`<branch>-wt-*` / recorded `<unit-id>` paths).
- On success: `git worktree remove .worktrees/<unit-id> && git branch -D <branch>-wt-<unit-id>`.
- On failure, escalation, or hard blocker: `git worktree remove --force .worktrees/<unit-id> && git branch -D <branch>-wt-<unit-id>`.
- After removing worktrees, prune stale metadata and remove `.worktrees/` if empty:
  `git worktree prune && rmdir .worktrees 2>/dev/null || true`

### 4. Verify Clean
- Confirm `git worktree list` has no remaining temporary `<branch>-wt-*` worktrees and `git status` is clean before `pr-description` or `publish-pr`.

## Output

Report integrated commit SHA(s) on `<branch>`, verification status, and confirmed worktree cleanup.
