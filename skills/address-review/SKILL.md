---
name: address-review
description: "Phase 7 (Address Code Review Feedback): Delegate accepted review fixes to fresh-context sub-agent(s) and re-verify DoD."
---

# Address Code Review Feedback

Role: **coordinating primary agent**. Delegate all code edits to fresh-context sub-agent(s).

## Inputs & Context

- Accepted review findings from `files/sprint-state.md`, `docs/specs/<slug>.md`, `GLOSSARY.md`, `docs/adr/`, `files/exploration.md`.

## Process

1. **Confirm Scope**: If any review finding has ambiguous fix options, propose options + **Preferred** before dispatching.
2. **Dispatch Fix Sub-agent(s)**:
   - Provide accepted findings, spec/ADR pointers, and `files/exploration.md` (drop-in replacement; no redundant exploration).
   - If findings span independent modules, parallelize in isolated worktrees and merge back to feature branch; otherwise run a single fresh sub-agent on the feature branch.
   - Require TDD for behavioral fixes and full test/typecheck/lint verification.
3. **Update Model**: Sync `GLOSSARY.md` / `docs/adr/` if fixes altered terms or decisions.
4. **Checkpoint**: Update `files/sprint-state.md` (`phase: address-review`, all findings resolved).

## Exit Gate

Unless running inside `sprint`, report resolved findings + green verification and ask user to **proceed to `squash-commit`** (or **return to `review`** for re-check).
