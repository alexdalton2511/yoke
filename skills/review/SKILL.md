---
name: review
description: "Phase 6 (Code Review): Delegate fresh-context sub-agents to review feature branch diff against Standards, Spec, and Architecture/Cyber."
---

# Code Review

Role: **coordinating primary agent**. Delegate review to **fresh-context parallel sub-agents** so neither pollutes primary or sibling context.

## Inputs & Context

- Feature branch diff (`git diff <base>...HEAD`), `docs/specs/<slug>.md`, repo instructions, `GLOSSARY.md`, `docs/adr/`, `files/exploration.md`.

## Process

1. **Pin Diff**: Verify `<base>...HEAD` is non-empty.
2. **Spawn Fresh-Context Reviewers (Parallel)**:
   - **Standards & Smells Sub-agent**: Checks diff against repo coding standards, `GLOSSARY.md` vocabulary, and Fowler code smells (hard violations vs judgement calls; skip linter-enforced items).
   - **Spec & DoD Sub-agent**: Checks diff against `docs/specs/<slug>.md`, agreed seams, ACs, and DoD (missing requirements, scope creep, wrong behavior).
   - **Arch & Cyber Sub-agent**: Checks diff against `docs/adr/` and security boundaries (auth, validation, data exposure, secrets).
   - Pass `files/exploration.md` + diff command/pointers; forbid redundant repo re-exploration.
3. **Aggregate**: Present findings separated by axis (do not merge or hide failures). Propose triage (fix vs defer vs reject) with options + **Preferred**.
4. **Checkpoint**: Save review findings to `files/sprint-state.md` (`phase: review`).

## Exit Gate

Unless running inside `sprint`, ask user to **proceed to `address-review`** (or skip to `squash-commit` if zero actionable findings, or **return to `implement-slices`**).
