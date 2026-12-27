---
name: refine
description: "Phase 2 (Refine): Synthesize/refine spec in docs/specs/, define vertical slices & test seams, and output copyable Acceptance Criteria."
---

# Refine

1. Read `GLOSSARY.md`, `docs/adr/`, and session scratch `exploration.md` + `sprint-state.md` (surgical lookups only if a seam fact is missing).
2. Write/update `docs/specs/<slug>.md` with required sections (`Problem Statement`, `Solution`, `User Stories`, `Implementation Decisions`, `Testing Decisions`, `Vertical Slices`, `Out of Scope`, optional `Further Notes`). Omit file paths and implementation code except essential prototype shapes.
3. Propose highest public test seams (ideal = 1) and order work as **tracer-bullet vertical slices** (numbered `**<Title>**`, `**Blocked by:**`, `**Delivers:**`, `- [ ]` ACs; use **expand–contract** for huge mechanical refactors). Keep joins, projections, schedule/domain math, multi-step writes, and privacy redaction server-side (thin client). Frame open choices as options + **Preferred** (auto-pick in `mode: autonomous`).
4. Validate spec and DAG via `python3 tools/yoke_ctl.py validate-spec docs/specs/<slug>.md` and `slice-order`.
5. Sync `GLOSSARY.md` / `docs/adr/` / `exploration.md`, checkpoint `sprint-state.md` (`phase: refine`), and output a copyable AC markdown block.

**Exit Gate (standalone)**: Present copyable ACs and ask to **proceed to `arch-cyber-review`** or **return to `discover`**.
