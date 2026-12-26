---
name: pr-description
description: "Phase 8 (PR Description): Generate a Conventional Commit PR title and concise, copyable bullet-point PR description explaining how the system changed, not what."
---

# PR Description

1. Verify clean branch state via `python3 tools/yoke_ctl.py worktree --repo . verify-clean` and confirm DoD checks are green.
2. Draft a Conventional Commit PR title (`python3 tools/yoke_ctl.py validate-commit "<title>"`, `≤50` chars) and 3–7 bullets grouped into **System Change** and **Verification** inside a copyable markdown block.
   - Describe **how the system changed** (behavior, seams, data/control flow, invariants, tradeoffs), never file-by-file changelogs or line counts.
3. Checkpoint `sprint-state.md` (`phase: pr-description`, `pr_title`, `status: complete`) if active.

**Exit Gate**: Present title + description block; when inside `sprint`/`auto-sprint`, hand off to `publish-pr`.
