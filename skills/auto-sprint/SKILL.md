---
name: auto-sprint
description: "Autonomous Sprint: Hands-off delivery of a brief through phases 1-8 to an open Pull Request against main, then interactive hand-off for follow-up feedback."
---

# Autonomous Sprint

Run `discover` → `refine` → `arch-cyber-review` → `dor-dod` → `implement-slices` → `review` → `address-review` → `pr-description` → `publish-pr` end-to-end with `mode: autonomous`, then switch to `mode: interactive` for follow-up feedback.

## Rules
- **Session Scratch & Isolation**: Store `sprint-state.md` and `exploration.md` out of repo in `/tmp/<repo>-<slug>/` (shared with subagents); delegate `discover` exploration, `implement-slices`, `review`, and `address-review` to fresh-context subagents. Wait reactively for `research` subagents.
- **Branch Isolation**: Never edit `main`. Fetch `origin/main`, branch `<type>/<slug>`, record `branch` and `base: origin/main` in `sprint-state.md`. Use `python3 tools/yoke_ctl.py branch-guard` and `parallel-worktree` for parallel tracks.
- **Autonomous Decisions**: Select **Preferred** wherever a phase presents options, recording assumptions and rationale in `sprint-state.md` (and `docs/specs/<slug>.md` when relevant).
- **Hard Blockers (Halt, cleanup worktrees, switch to `mode: interactive`)**:
  - Contradicting a settled ADR or core `GLOSSARY.md` invariant.
  - Unrelated baseline test failures on `origin/main`.
  - Missing core product intent risking destructive data/schema changes.
  - Sensitive files (`.env*`, `secrets.json`, `appsettings*.json`) blocking verification (if verifiable without editing them, proceed and add a copyable snippet to the PR).
- **Retry Bounds**: Max `1` backtrack from `implement-slices` to `refine`; max `2` `review` → `address-review` cycles.
- **PR & Hand-Off**: Unless the user asked not to publish/push (stop after `pr-description`), open a **Ready** PR via `publish-pr` (with **Assumptions & Tradeoffs** if non-trivial). Summarize outcome, verification, and assumptions; route follow-ups in `mode: interactive`.
