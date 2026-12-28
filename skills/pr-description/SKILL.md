---
name: pr-description
description: "Phase 8 (PR Description): Generate a Conventional Commit PR title and concise, copyable PR description focused on why the change is needed, with brief high-signal highlights of the approach."
---

# PR Description

1. Verify clean branch state via `python3 tools/yoke_ctl.py worktree --repo . verify-clean` and confirm DoD checks are green.
2. Draft a Conventional Commit PR title (`python3 tools/yoke_ctl.py validate-commit "<title>"`, `≤50` chars) and a copyable markdown description grouped into **Why**, **Approach** (optional, 1–3 bullets), and **Verification**:
   - **Why (primary)**: Explain the problem, user or operational impact, and constraints or tradeoffs motivating the change (draw from confirmed intent, spec, or ADRs when present).
   - **Approach (secondary, 1–3 bullets max)**: Include only high-level, high-signal behavioral shifts or architectural seams that orient the reviewer; never write file-by-file changelogs, line counts, or diff walkthroughs.
   - **Verification**: Briefly note the checks or tests confirming the change works.
3. Checkpoint `sprint-state.md` (`phase: pr-description`, `pr_title`, `status: complete`) if active.

**Exit Gate**: Present title + description block; when inside `sprint`/`auto-sprint`, hand off to `publish-pr`.
