---
name: parallel-worktree
description: "Shared primitive: Spawn temporary git worktrees for parallel agents, cherry-pick commits back onto the feature branch, and clean up worktrees and branches."
---

# Parallel Worktree

Use `yoke-ctl worktree` inside the active sprint worktree (`<worktree_path>`) to run parallel subagents while keeping commits linear on the active branch:

- **Spawn**: `yoke-ctl worktree --repo <worktree_path> spawn <unit-id>...` (requires non-`main`, clean tree; creates `~/.local/share/yoke/worktrees/<repo>/<slug>-wt-<unit-id>` on `<branch>-wt-<unit-id>` and prints `fork_sha`). Pass the spawned `worktree_path` in each Unit Context Pack (`workspace: "inherit"`).
- **Integrate**: `yoke-ctl worktree --repo <worktree_path> integrate --fork-sha <sha> <unit-id>...` (cherry-picks in deterministic order). Resolve conflicts, clean up, and re-verify in `<worktree_path>`.
- **Cleanup** (success, failure, or escalation): `yoke-ctl worktree --repo <worktree_path> cleanup [--force] <unit-id>...` (removes only temporary `<branch>-wt-<unit-id>` subagent worktrees, never the sprint worktree itself).
- **Verify Clean**: `yoke-ctl worktree --repo <worktree_path> verify-clean`

**Output**: Integrated commit SHA(s), verification status, and confirmed cleanup.
