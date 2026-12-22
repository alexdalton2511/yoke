---
name: dor-dod
description: "Phase 4 (DoR + DoD): Agree Definition of Ready & Definition of Done, and confirm human intent in minimal words."
---

# Definition of Ready + Definition of Done

Role: **coordinating primary agent**. Last human gate before parallel implementation.

## Inputs & Context

- `docs/specs/<slug>.md`, `GLOSSARY.md`, `docs/adr/`, `files/exploration.md`, `files/sprint-state.md`.

## Process

1. **Verify Definition of Ready (DoR)**:
   - Spec hardened; no unresolved ambiguities.
   - Vertical slices + blocking edges defined.
   - Test seams agreed.
   - `files/exploration.md` complete enough to replace sub-agent exploration.
   - Feature branch / base ref identified.
2. **Establish Definition of Done (DoD)**:
   - Propose concrete DoD checklist (all slice tests pass via TDD, typecheck/lint/build green, fresh-context review findings resolved, `GLOSSARY.md` & `docs/adr/` current, single feature commit). Offer options if scope-specific gates apply + **Preferred**.
3. **Confirm Intent (Mandatory Human Gate)**:
   - State the **intent behind the change in as few words as possible** (1 crisp sentence, ≤15 words).
   - Ask user to confirm intent + DoR/DoD before implementation begins.
4. **Checkpoint**: Update `files/sprint-state.md` (`phase: dor-dod`, confirmed intent, DoD).

## Exit Gate

Even inside `sprint`, pause for user confirmation of intent. Once confirmed, proceed to **`implement-slices`** (or return to `refine` / `arch-cyber-review` if intent mismatches).
