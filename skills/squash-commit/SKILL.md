---
name: squash-commit
description: "Phase 8 (Single Commit): Consolidate all feature branch changes into one Conventional Commit."
---

# Single Feature Commit

Role: **coordinating primary agent**.

## Inputs & Context

- Feature branch vs `<base>`, `files/sprint-state.md` (confirmed intent + spec slug).

## Process

1. **Verify Clean State**: Ensure all worktrees are merged/removed, no stray scratch/temp files exist, and DoD checks (tests/typecheck/lint) are green.
2. **Squash to Single Commit**:
   - Reset soft onto merge-base (`git merge-base <base> HEAD`) or squash-merge so feature branch holds **exactly 1 commit** ahead of `<base>` containing all changes (`GLOSSARY.md`, `docs/adr/`, `docs/specs/`, code, tests).
   - Stage all intended changes.
3. **Commit Message (Conventional Commits)**:
   - Format: `<type>: <description>` (`feat|fix|test|refactor|docs|chore`).
   - No body.
   - If user preference or message choice is ambiguous, propose candidate message(s) + **Preferred**.
4. **Checkpoint**: Update `files/sprint-state.md` (`phase: squash-commit`, commit SHA).

## Exit Gate

Unless running inside `sprint`, show `git log -1 --stat` and ask user to **proceed to `pr-description`** (or **return to `address-review`**).
