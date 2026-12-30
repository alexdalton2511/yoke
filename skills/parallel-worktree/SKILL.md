---
name: parallel-worktree
description: "Shared primitive: Spawn temporary git worktrees for parallel agents, cherry-pick commits back onto the feature branch, and clean up worktrees and branches."
---

# Parallel Worktree

Use `yoke-ctl worktree` to run parallel subagents while keeping commits linear on the active feature branch:

- **Spawn**: `yoke-ctl worktree --repo . spawn <unit-id>...` (requires non-`main`, clean tree; creates `.worktrees/<unit-id>` on `<branch>-wt-<unit-id>` and prints `fork_sha`). Pass `worktree_path` in each Unit Context Pack (`workspace: "inherit"`).
- **Integrate**: `yoke-ctl worktree --repo . integrate --fork-sha <sha> <unit-id>...` (cherry-picks in deterministic order). Resolve conflicts, clean up, and re-verify on the feature branch.
- **Cleanup** (success, failure, or escalation): `yoke-ctl worktree --repo . cleanup [--force] <unit-id>...`
- **Verify Clean**: `yoke-ctl worktree --repo . verify-clean`

**Output**: Integrated commit SHA(s), verification status, and confirmed cleanup.
