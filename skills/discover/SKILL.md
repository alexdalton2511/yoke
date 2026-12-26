---
name: discover
description: "Phase 1 (Discovery): Brief intake, bounded exploration brief, proposal-framed Q&A, constraints, tradeoffs, scope, and domain glossary initialization."
---

# Discovery

Clarify scope, domain terms, constraints, and seams up front, capturing repository context once in a compact `exploration.md` brief.

## Inputs & Context

- Read `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` if present.
- Read session scratch `sprint-state.md` and `exploration.md` if resuming or backtracking (out-of-repo session scratch: `<Artifact Directory>/scratch/` in Antigravity; session `files/` directory in Copilot).

## Process

1. **Intake**: Receive user brief. Identify domain terms, unknown seams, and blast radius.
2. **Fail-Fast Base Sync**: Before exploring, if on `main`, run `git fetch origin main` and verify `HEAD` parity (or check out `<type>/<slug>` from `origin/main` as soon as `<slug>` is known) so exploration never audits a stale base.
3. **Bounded Exploration Brief**: If `exploration.md` is missing or stale for the affected area, delegate broad or multi-module exploration to parallel read-only `research` subagents (keep narrow single-file lookups inline) to map relevant modules, public seams, conventions, and verification commands. Wait reactively while `research` subagents run instead of reading the same multi-file areas inline in the orchestrator. Synthesize into `exploration.md` (`≤120` lines; overwrite sections in place rather than appending logs) in session scratch using four headings:
   - `## Modules & Entrypoints`
   - `## Public Seams & Prior Art`
   - `## Invariants & Constraints`
   - `## Verification Commands`
4. **Interrogate via proposals**: Ask questions strictly as proposals:
   - State the constraint or ambiguity.
   - List 2–3 concrete options.
   - Mark ≥1 **Preferred** option with rationale.
   - In `mode: autonomous`, self-select **Preferred** for non-blocking ambiguities, record each assumption + rationale in `sprint-state.md`, and advance without pausing.
5. **Lock boundaries**: Agree on constraints, tradeoffs, and explicit out-of-scope items.
6. **Maintain domain model**: Before the first in-repo edit, if not already on a feature branch, checkout `<type>/<slug>` from `origin/main` (`git checkout -b <type>/<slug> origin/main`), recording `branch` and `base: origin/main` in `sprint-state.md` (if already on a feature branch, record it and stay on it). Record resolved terms in `GLOSSARY.md` (no implementation details). Record hard-to-reverse, non-obvious tradeoff decisions in `docs/adr/`.
7. **Checkpoint**: Update session scratch `sprint-state.md` (`phase: discover`, `status: complete`, key decisions, resolved `exploration.md` path).
8. **Repeat as needed**: Iterate through targeted exploration, proposal Q&A, and boundary locking until the domain model is complete and the brief is unambiguous.

## Exit Gate

When standalone, present a concise summary (Scope, Constraints, Tradeoffs, Exploration status) and ask the user to **proceed to `refine`** (or revisit discovery).
