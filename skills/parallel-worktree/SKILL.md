---
name: parallel-worktree
description: "Shared primitive: Spawn temporary git worktrees for parallel agents, cherry-pick commits back onto the feature branch, and clean up worktrees and branches."
---

# Parallel Worktree

Use `python3 tools/yoke_ctl.py worktree` to run parallel subagents while keeping commits linear on the active feature branch:

- **Spawn**: `python3 tools/yoke_ctl.py worktree --repo . spawn <unit-id>...` (requires non-`main`, clean tree; creates `.worktrees/<unit-id>` on `<branch>-wt-<unit-id>` and prints `fork_sha`). Pass `worktree_path` in each Unit Context Pack (`workspace: "inherit"`).
- **Integrate**: `python3 tools/yoke_ctl.py worktree --repo . integrate --fork-sha <sha> <unit-id>...` (cherry-picks in deterministic order). Resolve conflicts, clean up, and re-verify on the feature branch.
- **Cleanup** (success, failure, or escalation): `python3 tools/yoke_ctl.py worktree --repo . cleanup [--force] <unit-id>...`
- **Verify Clean**: `python3 tools/yoke_ctl.py worktree --repo . verify-clean`

**Output**: Integrated commit SHA(s), verification status, and confirmed cleanup.
