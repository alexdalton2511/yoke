---
name: sprint
description: "Sprint workflow: Sequence phases 1-8 (discover through PR description) with shared exploration context, human gates, and phase backtracking."
---

# Sprint Workflow

Sequence phases 1–8 in order while keeping context compact through out-of-repo session scratch files (`exploration.md` and `sprint-state.md`).

## Phase Chain

1. `discover` → 2. `refine` → 3. `arch-cyber-review` → 4. `dor-dod` → 5. `implement-slices` → 6. `review` → 7. `address-review` → 8. `pr-description` → (optional) `publish-pr` → (optional) `retro`

## Workflow Rules

- **Session Scratch Storage**: Store `sprint-state.md` and `exploration.md` in the out-of-repo session scratch directory (Antigravity: `<Artifact Directory>/scratch/`; Copilot: session `files/` directory). Never write or commit them inside the git working tree.
- **Context Isolation**: Orchestrator shares a single conversation window across planning and execution; delegate heavy exploration (`discover`), slice execution (`implement-slices`), 3-axis diff review (`review`), and review fixes (`address-review`) to fresh-context subagents so the coordinator stays compact and avoids compaction. Keep planning, human gates, and narrow single-file lookups inline.
- **State & Backtracking**: Maintain `sprint-state.md` (current phase, `<slug>`, `<base>`, `≤15`-word confirmed intent, DoD, slice graph status + commit SHAs, review status). The user may jump back to any prior phase at any time; resume forward from that phase and invalidate only downstream artifacts affected by the change.
- **Branch Isolation**: Never edit or commit on `main`. Once `<slug>` is known in `discover` (before the first in-repo edit), if on `main`, run `git fetch origin main` and checkout `<type>/<slug>` from `origin/main` (`git checkout -b <type>/<slug> origin/main`), recording `branch` and `base: origin/main` in `sprint-state.md`. Keep atomic Conventional Commits on the feature branch (`main` uses squash merge). Spawn temporary git worktrees only for parallel subagents via `parallel-worktree`, integrating their commits, cleaning up, and re-verifying on the feature branch before proceeding.
- **Exploration Brief**: Maintain `exploration.md` (`≤120` lines, overwritten in place) across all phases so downstream phases and implementation units never re-scan the repository.
- **Domain Model**: Continuously read and update `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` across phases.
- **Proposal Framing**: Frame every user question as concrete options plus at least one **Preferred** option with concise rationale.
- **Automatic Sequencing vs Human Gates**:
  - Auto-advance between phases when no ambiguity or risk exists.
  - **Always pause** for user input on: Discovery proposals, `dor-dod` intent confirmation (`≤15` words), mid-sprint scope changes that conflict with completed or active slices, and ambiguous review triage.
- **Mid-Flight Scope Changes**: When the user introduces changes mid-implementation, compare them against the slice graph in `sprint-state.md`, propose how to adapt (update pending slices, rework affected slices, or backtrack to `refine` — options + **Preferred**), and refresh `docs/specs/<slug>.md` and `exploration.md` before continuing.
