---
name: bug
description: "Lightweight 2-gate surgical bug workflow (triage -> fix-and-verify) using implement-unit, with clean escalation back into sprint."
---

# Bug (2-Gate Surgical Fix)

## Gate 1 — Triage
1. Trace and reproduce; write out-of-repo `exploration.md` and verify via `yoke-ctl validate-exploration <path>`.
2. Present root cause, options + **Preferred**, agreed regression seam, and `≤15`-word fix intent (`validate-intent`).
3. If root cause exposes a missing domain model, architectural flaw, or `>1` slice, escalate into `refine` or `arch-cyber-review` carrying `exploration.md` + `sprint-state.md`.

*Pause for confirmation before editing.*

## Gate 2 — Fix & Verify
1. Pull latest `main` and create `~/.local/share/yoke/worktrees/<repo>/<slug>` on `fix/<slug>` via `yoke-ctl worktree --repo . create fix/<slug>` (unless already in a dedicated non-`main` worktree). Build a **Unit Context Pack** with `worktree_path` and run `implement-unit`.
2. Run `review` (Spec axis verifies bug invariant + regression test), then `address-review` if needed.
3. Keep atomic Conventional Commits on the fix branch and offer `pr-description` / `publish-pr` / `retro`.
