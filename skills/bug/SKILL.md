---
name: bug
description: "Lightweight 2-gate surgical bug workflow (triage -> fix-and-verify) using implement-unit, with clean escalation back into sprint."
---

# Bug (2-Gate Surgical Fix)

Lightweight two-gate workflow for isolated defects, with clean escalation into `sprint` phases if scope expands.

## Gate 1 — Triage

1. **Trace & Repro**: Perform targeted trace and reproduction of the defect; write or overwrite session scratch `exploration.md` (`≤120` lines) with affected module, public seam, verification commands, and failing invariant.
2. **Propose & Confirm**: Present root cause, fix options (+ **Preferred**), agreed regression seam, and `≤15`-word fix intent.
3. **Escalation Check**: If root cause exposes a missing domain model, architectural flaw, or `>1` vertical slice, propose feeding directly into `refine` or `arch-cyber-review` (carrying forward session scratch `exploration.md` + `sprint-state.md`).

*Pause for user confirmation of intent/fix option (or escalation).*

## Gate 2 — Fix & Verify

1. **Implement**: Never edit or commit on `main`; if on `main`, run `git fetch origin main` and checkout `fix/<slug>` from `origin/main` (`git checkout -b fix/<slug> origin/main`) first. Assemble a **Unit Context Pack** (failing invariant, agreed regression seam, `exploration.md`, `GLOSSARY.md` + relevant `docs/adr/`) and execute `implement-unit` on the active fix branch.
2. **Review**: Run `review` against the fix diff (Spec axis verifies bug invariant + regression test).
3. **Address Findings**: If actionable findings exist, run `address-review`.
4. **Finalize**: Keep atomic Conventional Commits on the fix branch (`main` uses squash merge), then offer `pr-description` / `publish-pr` / `retro`.
