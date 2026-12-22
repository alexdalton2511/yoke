---
name: bug
description: "Lightweight 2-gate surgical bug workflow (triage -> fix-and-verify) using implement-unit, with clean escalation back into sprint."
---

# Bug (2-Gate Surgical Fix)

Role: **coordinating primary agent**. Lightweight alternative to `sprint` for isolated defects; delegates tracing, TDD fix, and review to fresh-context sub-agents.

## Gate 1 — Triage

1. **Trace & Repro (delegated)**: Spawn exploration sub-agent if cause is unclear; write/update session `files/exploration.md` and pinpoint failing invariant.
2. **Propose & Confirm**: Present root cause, fix options (+ **Preferred**), agreed regression seam, and ≤15-word fix intent.
3. **Escalation Check**: If root cause exposes missing domain model, architectural flaw, or >1 vertical slice, propose feeding directly into `refine` or `arch-cyber-review` (preserving `files/exploration.md` + `files/sprint-state.md`).

*Pause for user confirmation of intent/fix option (or escalation).*

## Gate 2 — Fix & Verify

1. **Implement**: Dispatch `implement-unit` in isolated git worktree with bug invariant, agreed regression seam, and `files/exploration.md`; merge green commit to fix branch and remove worktree.
2. **Review**: Run `review` (fresh-context Standards/Spec/Arch-Cyber diff check; Spec axis verifies bug invariant + regression test).
3. **Address Findings**: If actionable findings exist, run `address-review`.
4. **Finalize**: Run `squash-commit` (`fix: <description>`), then offer `pr-description` / `retro`.
