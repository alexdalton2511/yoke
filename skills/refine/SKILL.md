---
name: refine
description: "Phase 2 (Refine): Synthesize/refine spec in docs/specs/, define vertical slices & test seams, and output copyable Acceptance Criteria."
---

# Refine

Role: **coordinating primary agent**.

## Inputs & Context

- Read `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session `files/exploration.md` + `files/sprint-state.md`.

## Process

1. **Draft/Refine Spec**: Write or update `docs/specs/<slug>.md` using canonical `GLOSSARY.md` terms. No stale file paths or implementation code (unless encoding a precise state machine/schema/type contract).
2. **Define Seams & Vertical Slices**:
   - Propose highest public test seams (prefer existing seams; ideal = 1).
   - Partition work into independent **tracer-bullet vertical slices** (end-to-end behavior, verifiable alone, sized for one fresh sub-agent context) with explicit blocking edges.
   - Frame any open slice/seam choices as proposals with options + **Preferred**.
3. **Generate Copyable Acceptance Criteria**: Emit a clean, human-readable markdown code block of Given/When/Then or checklist ACs ready to paste directly into a ticket.
4. **Maintain Model & Handoff**: Update `GLOSSARY.md` / `docs/adr/` if new terms/decisions emerged. Refresh `files/exploration.md` if new seams were identified.
5. **Checkpoint**: Update `files/sprint-state.md` (`phase: refine`, spec path, slice graph).

## Exit Gate

Unless running inside `sprint`, output the copyable AC block and ask user to **proceed to `arch-cyber-review`** or **return to `discover`**.
