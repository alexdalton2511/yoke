---
name: publish-pr
description: "Shared primitive: Push the feature branch and open or update a Pull Request against main via gh."
---

# Publish PR

1. Run `python3 tools/yoke_ctl.py worktree --repo . verify-clean` and confirm at least one commit exists ahead of `<base>` (default `origin/main`).
2. In `mode: interactive`, show branch, target (`main`), title, and body and confirm before pushing. Proceed automatically in `mode: autonomous`.
3. Push `git push -u origin <branch>` (or `git push` for updates). Never push to `main`.
4. Open via `gh pr create --base main --title "<pr-title>" --body "<summary>"` (append `Closes #<issue>` and `## Assumptions & Tradeoffs` when applicable), or update existing PR via `gh pr edit`. Never merge.
5. Record `pr_number` / `pr_url` in `sprint-state.md` and stay on the feature branch.

**Output**: PR URL, branch name, and head commit SHA.
