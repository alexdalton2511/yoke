---
name: auto-sprint
description: "Autonomous Sprint: Hands-off delivery of a brief through phases 1-8 to an open Pull Request against main, then interactive hand-off for follow-up feedback."
---

# Autonomous Sprint

Run `discover` → `refine` → `arch-cyber-review` → `dor-dod` → `implement-slices` → `review` → `address-review` → `pr-description` → `publish-pr` end-to-end with `mode: autonomous`, then switch to `mode: interactive` for follow-up feedback.

## Rules
- **Session Scratch & Isolation**: Store `sprint-state.md`, `exploration.md`, and `spec.md` out of repo in `/tmp/<repo>-<slug>/` (shared with subagents); delegate `discover` exploration, `implement-slices`, `review`, and `address-review` to fresh-context subagents. Wait reactively for `research` subagents.
- **Worktree Isolation**: Never edit `main`. On `discover`, pull latest `main` and create `~/.local/share/yoke/worktrees/<repo>/<slug>` on `<type>/<slug>` (`yoke-ctl worktree --repo . create <type>/<slug>`); record `worktree_path`, `branch`, `base: main`, and `base_sha` in `sprint-state.md`. Run all phases inside `worktree_path`; use `parallel-worktree` for parallel tracks.
- **Autonomous Decisions**: Select **Preferred** wherever a phase presents options, recording assumptions and rationale in `sprint-state.md` (and `/tmp/<repo>-<slug>/spec.md` when relevant).
- **Hard Blockers (Halt, cleanup temporary `-wt-` worktrees—keep sprint worktree—and switch to `mode: interactive`)**:
  - Contradicting a settled ADR or core `GLOSSARY.md` invariant.
  - Unrelated baseline test failures on `main`.
  - Missing core product intent risking destructive data/schema changes.
  - Related changes merged to `main` (or rebase conflict) found during pre-publish `sync-main` requiring an alignment proposal.
  - Sensitive files (`.env*`, `secrets.json`, `appsettings*.json`) blocking verification (if verifiable without editing them, proceed and add a copyable snippet to the PR).
- **Retry Bounds**: Max `1` backtrack from `implement-slices` to `refine`; max `2` `review` → `address-review` cycles.
- **PR & Hand-Off**: Unless the user asked not to publish/push (stop after `pr-description`), open a **Ready** PR via `publish-pr` (with **Assumptions & Tradeoffs** if non-trivial). Summarize outcome, verification, and assumptions; route follow-ups in `mode: interactive`.
