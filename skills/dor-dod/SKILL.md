---
name: dor-dod
description: "Phase 4 (DoR + DoD): Agree Definition of Ready & Definition of Done, and confirm human intent in minimal words."
---

# Definition of Ready + Definition of Done

Final human alignment gate before implementation begins.

## Inputs & Context

- `docs/specs/<slug>.md`, `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session scratch `exploration.md` + `sprint-state.md`.

## Process

1. **Verify Definition of Ready (DoR)**:
   - Spec hardened; no unresolved ambiguities.
   - Vertical slices + blocking edges defined.
   - Test seams agreed.
   - `exploration.md` complete enough for zero-re-exploration implementation.
   - Feature branch / `<base>` ref identified.
2. **Establish Definition of Done (DoD)**:
   - Propose concrete DoD checklist (all slice tests pass via TDD, typecheck/lint/build green, review findings resolved, `GLOSSARY.md` & `docs/adr/` current, clean feature branch with atomic Conventional Commits). Offer options if scope-specific gates apply + **Preferred**.
3. **Confirm Intent (Mandatory Human Gate)**:
   - State the **intent behind the change in as few words as possible** (1 crisp sentence, `≤15` words).
   - Ask the user to confirm intent + DoR/DoD before implementation begins.
4. **Checkpoint**: Update session scratch `sprint-state.md` (`phase: dor-dod`, confirmed intent, DoD).

## Exit Gate

Even inside `sprint`, pause for user confirmation of intent. Once confirmed, proceed to **`implement-slices`** (or return to `refine` / `arch-cyber-review` if intent mismatches). In `mode: autonomous`, record the `≤15`-word derived intent and DoD in `sprint-state.md` and auto-proceed to `implement-slices` if DoR passes (halt only if DoR fails).
