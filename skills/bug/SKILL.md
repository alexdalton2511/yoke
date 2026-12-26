---
name: bug
description: "Lightweight 2-gate surgical bug workflow (triage -> fix-and-verify) using implement-unit, with clean escalation back into sprint."
---

# Bug (2-Gate Surgical Fix)

## Gate 1 — Triage
1. Trace and reproduce; write out-of-repo `exploration.md` and verify via `python3 tools/yoke_ctl.py validate-exploration <path>`.
2. Present root cause, options + **Preferred**, agreed regression seam, and `≤15`-word fix intent (`validate-intent`).
3. If root cause exposes a missing domain model, architectural flaw, or `>1` slice, escalate into `refine` or `arch-cyber-review` carrying `exploration.md` + `sprint-state.md`.

*Pause for confirmation before editing.*

## Gate 2 — Fix & Verify
1. If on `main`, fetch `origin/main` and checkout `fix/<slug>` (`branch-guard`). Build a **Unit Context Pack** and run `implement-unit`.
2. Run `review` (Spec axis verifies bug invariant + regression test), then `address-review` if needed.
3. Keep atomic Conventional Commits on the fix branch and offer `pr-description` / `publish-pr` / `retro`.
