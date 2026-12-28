---
name: sprint
description: "Sprint workflow: Sequence phases 1-8 (discover through PR description) with shared exploration context, human gates, and phase backtracking."
---

# Sprint Workflow

Phase chain: `discover` → `refine` → `arch-cyber-review` → `dor-dod` → `implement-slices` → `review` → `address-review` → `pr-description` → (optional) `publish-pr` → (optional) `retro`.

## Rules
- **Session Scratch**: Keep `sprint-state.md` and `exploration.md` out of the repo in `/tmp/<repo>-<slug>/` (shared across parent and subagents; session `files/` in Copilot). Validate via `python3 tools/yoke_ctl.py validate-exploration <path>`.
- **Context Isolation**: Keep the orchestrator compact; delegate `discover` broad exploration, `implement-slices`, `review`, and `address-review` to fresh-context subagents. Keep planning, human gates, and narrow lookups inline.
- **Branch Isolation**: Never edit or commit on `main`. Fetch `origin/main` first, then checkout `<type>/<slug>` from `origin/main` before the first edit (`python3 tools/yoke_ctl.py branch-guard`). Use `parallel-worktree` only for parallel subagents.
- **Domain Model**: Read and update `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` continuously.
- **Human Gates**: Frame questions as 2–3 concrete options + **Preferred** rationale. Always pause on Discovery proposals, `dor-dod` intent (`≤15` words), conflicting mid-sprint scope changes, and ambiguous review triage; auto-advance otherwise.
- **Backtracking**: On jump-back or mid-flight scope change, invalidate only downstream artifacts affected in `sprint-state.md` and update spec + `exploration.md` before continuing.
