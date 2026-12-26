---
name: pr-description
description: "Phase 8 (PR Description): Generate a Conventional Commit PR title and concise, copyable bullet-point PR description explaining how the system changed, not what."
---

# PR Description

Generate a concise, copyable pull request summary explaining behavioral and architectural shifts.

## Inputs & Context

- Feature branch diff against `<base>` (`git diff <base>...HEAD`, `git log <base>..HEAD --oneline`), `docs/specs/<slug>.md`, `docs/adr/`, and session scratch `sprint-state.md` (confirmed intent, if active).

## Rules

- **How the system changed, not what**: Describe behavioral shifts, new/altered seams, data/control flow, invariants, and architectural/security tradeoffs.
- **Forbidden**: File-by-file changelogs, line counts, "updated X.cs / added Y.dart" inventories.
- **Format**: Concise bullet points inside a copyable markdown code block.

## Process

1. Verify clean feature branch state (`parallel-worktree` verify-clean): no untracked scratch/temp files, no leftover parallel worktrees, all intended changes committed ahead of `<base>`, and DoD checks green.
2. Draft a Conventional Commit PR title (`<type>: <description>`, `≤50` chars, for squash merge onto `main`) and synthesize intent + branch diff (`<base>...HEAD`) + ADRs into 3–7 high-signal bullets grouped at most into **System Change** and **Verification**.
3. Output the PR title and copyable markdown description block.
4. Update session scratch `sprint-state.md` (`phase: pr-description`, `pr_title`, `status: complete`) if active.

## Exit Gate

Present the PR title and copyable PR description. If the user wants edits or earlier-phase rework, offer to **return to any prior phase**; otherwise sprint complete. When orchestrated by `sprint` or `auto-sprint`, pass the PR title and formatted summary to `publish-pr` (confirm before pushing in `mode: interactive`; proceed automatically in `mode: autonomous`).
