---
name: discover
description: "Phase 1 (Discovery): Brief, proposal-framed Q&A, constraints, tradeoffs, scope, domain glossary init, and exploration handoff artifact."
---

# Discovery

Role: **coordinating primary agent**. Delegate heavy codebase exploration to sub-agents to keep primary context clean.

## Inputs & Context

- Read `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` if present.
- Read session `files/sprint-state.md` if resuming/backtracking.

## Process

1. **Intake**: Receive user brief. Identify domain terms, unknown seams, and blast radius.
2. **Explore (delegated)**: If codebase context is missing or stale, spawn exploration sub-agent(s) to map relevant modules, seams, conventions, and test/build commands. Write/update session `files/exploration.md` as a **drop-in replacement** for any future sub-agent exploration.
3. **Interrogate via proposals**: Ask questions strictly as proposals:
   - State the constraint/ambiguity.
   - List 2–3 concrete options.
   - Mark ≥1 **Preferred** option with rationale.
4. **Lock boundaries**: Agree on constraints, tradeoffs, and explicit out-of-scope items.
5. **Maintain domain model**: Record resolved terms in `GLOSSARY.md` (no implementation details). Record hard-to-reverse, non-obvious tradeoff decisions in `docs/adr/`.
6. **Checkpoint**: Update `files/sprint-state.md` (`phase: discover`, `status: complete`, key decisions).
7. **Repeat as needed**: Iterate through exploration, interrogation, and boundary locking until the domain model is sufficiently complete and the user brief is fully understood.

## Exit Gate

Unless running inside `sprint`, present a terse summary (Scope, Constraints, Tradeoffs, Exploration status) and ask user to **proceed to `refine`** (or revisit discovery).
