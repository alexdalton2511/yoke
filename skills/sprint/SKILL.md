---
name: sprint
description: "Sprint workflow: Sequence phases 1-8 (discover through PR description) with shared exploration context, human gates, and phase backtracking."
---

# Sprint Workflow

Phase chain: `discover` → `refine` → `arch-cyber-review` → `dor-dod` → `implement-slices` → `review` → `address-review` → `pr-description` → (optional) `publish-pr` → (optional) `retro`.

## Rules
- **Session Scratch**: Keep `sprint-state.md`, `exploration.md`, and `spec.md` out of the repo in `/tmp/<repo>-<slug>/` (shared across parent and subagents; session `files/` in Copilot). Validate via `yoke-ctl validate-exploration <path>` and `validate-spec <path>`.
- **Context Isolation**: Keep the orchestrator compact; delegate `discover` broad exploration, `implement-slices`, `review`, and `address-review` to fresh-context subagents. Keep planning, human gates, and narrow lookups inline.
- **Worktree Isolation**: Never edit or commit on `main`. On `discover`, pull latest `main` and create `~/.local/share/yoke/worktrees/<repo>/<slug>` on `<type>/<slug>` via `yoke-ctl worktree --repo . create <type>/<slug>`; run all phases inside `worktree_path` (`yoke-ctl branch-guard --repo <worktree_path>`). Use `parallel-worktree` only for parallel subagents inside `worktree_path`.
- **Domain Model**: Read and update `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` continuously.
- **Human Gates**: Frame questions as 2–3 concrete options + **Preferred** rationale. Always pause on Discovery proposals, `dor-dod` intent (`≤15` words), conflicting mid-sprint scope changes, pre-publish alignment proposals when `main` received related changes, and ambiguous review triage; auto-advance otherwise.
- **Backtracking**: On jump-back or mid-flight scope change, invalidate only downstream artifacts affected in `sprint-state.md` and update spec + `exploration.md` before continuing.
