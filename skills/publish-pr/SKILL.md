---
name: publish-pr
description: "Shared primitive: Push the feature branch and open or update a Pull Request against main via gh."
---

# Publish PR

Push the active feature branch and open or update a Ready Pull Request against `main` via `gh`.

## Inputs & Context

- Active feature branch ahead of `<base>` (default `origin/main`).
- Formatted summary from `pr-description`.
- Optional session scratch `sprint-state.md` (`mode`, `pr_number`, `pr_url`, `assumptions`, linked issue).

## Process

1. **Branch & Tree Sanity**: Confirm the current branch is not `main` (fail fast if on `main`), the working tree is clean, and at least one commit exists ahead of `<base>`.
2. **Confirm (Interactive Only)**: In `mode: interactive` (default), show the branch name, target base (`main`), PR title, and PR body and ask for confirmation before pushing or creating/updating. In `mode: autonomous`, proceed automatically.
3. **Push Branch**: Run `git push -u origin <branch>` for a new PR, or `git push --force-with-lease` when updating an existing PR after squashed follow-up edits. Never push directly to `main`.
4. **Create or Update PR**:
   - If no PR exists for the branch (`gh pr view` fails / no `pr_number` in `sprint-state.md`): create a Ready PR via `gh pr create --base main --title "<commit subject>" --body "<summary>"` (append `Closes #<issue>` if linked, and an `## Assumptions & Tradeoffs` section when non-trivial assumptions, deferred review notes, or manual config snippets exist).
   - If a PR already exists: run `gh pr edit` to update the body if system behavior, verification, or assumptions changed.
   - Never merge the PR.
5. **Checkpoint**: Record `pr_number` and `pr_url` in `sprint-state.md` if active. Keep the worktree intact for follow-up feedback.

## Output

Report PR URL, branch name, and commit SHA.
