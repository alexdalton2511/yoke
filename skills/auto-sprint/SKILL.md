---
name: auto-sprint
description: "Autonomous Sprint: Hands-off delivery of a brief through phases 1-8 to an open Pull Request against main, then interactive hand-off for follow-up feedback."
---

# Autonomous Sprint

Deliver a feature or change end-to-end from a prompt without human-in-the-loop pauses, opening a verified PR against `main` (squash-merged on `main`) and preserving session state for interactive follow-up.

## Phase Chain

1. `discover` → 2. `refine` → 3. `arch-cyber-review` → 4. `dor-dod` → 5. `implement-slices` → 6. `review` → 7. `address-review` → 8. `pr-description` → 9. `publish-pr`

## Workflow Rules

- **Session Scratch Storage**: Maintain `sprint-state.md` and `exploration.md` (`≤120` lines, overwritten in place) in out-of-repo session scratch (`<Artifact Directory>/scratch/`). Never write or commit them inside the git working tree.
- **Mode Lifecycle**: Initialize `mode: autonomous` in `sprint-state.md` for phases 1–9. After `publish-pr` completes (or on a hard blocker), switch to `mode: interactive` so any follow-up message in the same session runs with normal `sprint` human gates.
- **Context Isolation**: Keep the orchestrator compact; delegate broad exploration (`discover`), slice execution (`implement-slices`), 3-axis diff review (`review`), and review fixes (`address-review`) to fresh-context subagents. Wait reactively while `research` subagents run instead of reading the same multi-file areas inline in the orchestrator.
- **Branch Isolation**: Never edit or commit on `main`. Fetch `origin/main` before broad exploration in `discover` so exploration never audits a stale local `main`. Once `<slug>` is known in `discover` (before the first in-repo edit), if currently on `main`, checkout `<type>/<slug>` from `origin/main` (`git checkout -b <type>/<slug> origin/main`). Record `branch` and `base: origin/main` in `sprint-state.md`. Keep atomic Conventional Commits on the feature branch (`main` uses squash merge). Spawn temporary git worktrees only for parallel agents via `parallel-worktree`, integrating their commits and cleaning up before publishing the PR. Stay on the feature branch after opening the PR for follow-up edits.
- **Autonomous Decisions**: Whenever an underlying phase would propose options + **Preferred**, select **Preferred**, record the assumption and rationale in `sprint-state.md` (and `docs/specs/<slug>.md` where relevant), and auto-advance.
- **Hard Blockers (Stop & Escalate)**: Halt cleanly (do not open a PR), run `parallel-worktree` cleanup for any active temporary worktrees, switch to `mode: interactive`, and reply with concrete options + **Preferred** if:
  - Implementing requires contradicting a settled ADR (`docs/adr/`) or core `GLOSSARY.md` invariant.
  - Unrelated baseline tests fail on `origin/main`.
  - Core product intent is missing and guessing risks destructive data or schema changes.
  - Sensitive files (`.env`, `secrets.json`, `appsettings.json`) block verification (if code can still be built and verified without editing them, proceed and include a copyable manual config snippet in the PR).
- **Retry Bounds**:
  - At most **1** backtrack from `implement-slices` to `refine` on seam mismatch.
  - At most **2** `review` → `address-review` cycles (re-run `review` once after fixes; if hard findings remain after cycle 2, halt and escalate).
- **Ready PR Policy**: Open a **Ready** PR via `publish-pr` whenever DoD is green, appending an **Assumptions & Tradeoffs** section if any non-trivial assumptions, deferred review items, or manual config snippets exist.
- **Hand-Off Summary**: After `publish-pr`, present a concise, mobile-friendly summary: PR URL, system changes, verification status, and any assumptions, deferred review items, or manual config snippets.
- **Interactive Follow-Up (Post-PR)**: On later user messages, load `sprint-state.md` + `exploration.md` in `mode: interactive`. Route narrow tweaks through `address-review` → `publish-pr` (push follow-up commit(s) + `gh pr edit` if title, behavior, verification, or assumptions changed), or backtrack via `sprint` rules for scope changes.
