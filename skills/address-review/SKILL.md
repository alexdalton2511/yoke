---
name: address-review
description: "Phase 7 (Address Code Review Feedback): Resolve accepted review findings via TDD and re-verify DoD."
---

# Address Code Review Feedback

Resolve accepted review findings with bounded context and full DoD verification.

## Inputs & Context

- Accepted review findings (from session scratch `sprint-state.md` or active review output), `docs/specs/<slug>.md`, `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session scratch `exploration.md`.

## Process

1. **Confirm Scope**: If any accepted review finding has ambiguous fix options, propose options + **Preferred** before editing. In `mode: autonomous`, self-select **Preferred** for each accepted finding and advance.
2. **Apply Fixes via `implement-unit` (Delegated)**:
   - Assemble a **Unit Context Pack** containing accepted findings, spec/ADR pointers, and `exploration.md` (no redundant repository re-exploration).
   - Spawn a fresh-context `self` subagent running `implement-unit` through Red → Green TDD for behavioral fixes, full test/typecheck/formatter/analyzer verification, and a Conventional Commit checkpoint. For a single batch, run directly on the active feature branch (`workspace: "inherit"`). For parallel disjoint-module batches, record `<fork-sha>`, spawn temporary git worktrees from clean feature branch `HEAD` (`git worktree add .worktrees/<batch-id> -b <branch>-wt-<batch-id> HEAD`), pass `worktree_path` to each `self` subagent (`workspace: "inherit"`), pull commits back onto the feature branch (`git cherry-pick <fork-sha>..<branch>-wt-<batch-id>`), remove each temporary worktree and branch (`git worktree remove .worktrees/<batch-id> && git branch -D <branch>-wt-<batch-id>`), and re-verify on the feature branch.
3. **Sync Model & Context**: Update `GLOSSARY.md`, `docs/adr/`, and `exploration.md` (overwrite in place) if fixes altered terms or architectural boundaries.
4. **Checkpoint**: Update session scratch `sprint-state.md` (`phase: address-review`, all accepted findings resolved) if active.

## Exit Gate

When standalone, report resolved findings + green verification and ask the user to **proceed to `pr-description`** (or **return to `review`** for re-check).
