---
name: squash-commit
description: "Phase 8 (Single Commit): Consolidate all feature branch changes into one Conventional Commit."
---

# Single Feature Commit

Consolidate all feature branch changes ahead of `<base>` into one verified Conventional Commit.

## Inputs & Context

- Feature branch vs `<base>`, session scratch `sprint-state.md` (confirmed intent + spec slug, if active).

## Process

1. **Verify Clean State**: Confirm the git working tree has no untracked scratch or temporary files, all intended changes are present on the feature branch, and DoD checks (tests, typecheck, formatter/analyzers) are green.
2. **Squash to Single Commit**:
   - Reset soft onto merge-base (`git merge-base <base> HEAD`) so the feature branch holds **exactly 1 commit** ahead of `<base>` containing all intended changes (`GLOSSARY.md`, `docs/adr/`, `docs/specs/`, code, tests).
   - Stage all intended changes.
3. **Commit Message (Conventional Commits)**:
   - Format: `<type>: <description>` (`feat|fix|test|refactor|docs|chore`), subject `≤50` chars, no body.
   - If user preference or message choice is ambiguous, propose candidate message(s) + **Preferred**.
   - In `mode: autonomous`, select the **Preferred** Conventional Commit subject and advance.
4. **Checkpoint**: Update session scratch `sprint-state.md` (`phase: squash-commit`, commit SHA) if active.

## Exit Gate

When standalone, show `git log -1 --stat` and ask the user to **proceed to `pr-description`** (or **return to `address-review`**).
