---
name: implement-slices
description: "Phase 5 (Implement Vertical Slices): Parallel TDD sub-agents in isolated git worktrees, drop-in exploration handoff, mid-flight steering/cancellation."
---

# Implement Vertical Slices

Role: **coordinating primary agent**. Never write slice code directly in primary context; delegate to background sub-agents.

## Inputs & Context

- `docs/specs/<slug>.md` (slice graph + seams), `GLOSSARY.md`, `docs/adr/`, `files/exploration.md`, `files/sprint-state.md`.

## Process

1. **Frontier Dispatch**: Identify unblocked slices. For each slice, create an isolated git worktree off the feature branch and spawn a background sub-agent executing `implement-unit`.
2. **Sparse Context Handoff**: Pass pointers only to `implement-unit`:
   - Spec path + target slice ID + agreed seams.
   - `files/exploration.md` (drop-in replacement; no repo re-exploration).
   - `GLOSSARY.md` + relevant `docs/adr/` paths.
3. **Mid-Flight Interaction**:
   - Primary agent remains responsive while sub-agents run.
   - User may queue new changes: evaluate against in-flight slices.
   - If a queued change **conflicts** with an in-flight sub-agent, propose cancelling the conflicting sub-agent (options + **Preferred**) and re-dispatch after updating spec/`exploration.md`.
4. **Integrate Frontier**:
   - As each sub-agent finishes green, cherry-pick/merge its worktree commit onto the feature branch, remove its worktree, and dispatch newly unblocked slices.
   - Keep `GLOSSARY.md`, `docs/adr/`, and `files/exploration.md` updated if implementation reveals new terms/constraints.
5. **Checkpoint**: Update `files/sprint-state.md` (`phase: implement-slices`, completed slices, feature branch).

## Exit Gate

Unless running inside `sprint`, summarize merged slices + test status and ask user to **proceed to `review`** (or **return to `refine`** if scope shifted).
