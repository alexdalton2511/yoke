---
name: refine
description: "Phase 2 (Refine): Synthesize/refine spec in /tmp/<repo>-<slug>/spec.md, define vertical slices & test seams, and link all produced artifacts."
---

# Refine

1. Read `GLOSSARY.md`, `docs/adr/`, and session scratch `exploration.md` + `sprint-state.md` (surgical lookups only if a seam fact is missing).
2. Outside the repo, write/update `/tmp/<repo>-<slug>/spec.md` with required sections (`Problem Statement`, `Solution`, `User Stories`, `Implementation Decisions`, `Testing Decisions`, `Vertical Slices`, `Out of Scope`, optional `Further Notes`). Omit file paths and implementation code except essential prototype shapes.
3. Propose highest public test seams (ideal = 1) and order work as **tracer-bullet vertical slices** (numbered `**<Title>**`, `**Blocked by:**`, `**Delivers:**`, `- [ ]` ACs; use **expand–contract** for huge mechanical refactors). Keep joins, projections, schedule/domain math, multi-step writes, and privacy redaction server-side (thin client). Frame open choices as options + **Preferred** (auto-pick in `mode: autonomous`).
4. Validate spec and DAG via `yoke-ctl validate-spec /tmp/<repo>-<slug>/spec.md` and `slice-order`.
   - **Formal trigger (opt-in, high ROI only):** Trigger TLA+ (`formal/tla/*.tla`) for concurrency, locks, `If-Match` retries, external API hand-offs, lazy/background transitions, or crash-resumable multi-step migrations; trigger stdlib-only Lean 4 (`formal/lean/*.lean`, no Mathlib) for crown-jewel pure invariants (privacy/redaction, calendar math, reconciliation preservation, partition rules). Keep defaults, copy, regex/slug formatting, DTO/REPR wiring, and `.NET` runtime seams in unit/architecture tests. When TLA+ triggers, commit equally named `<Spec>.tla`, `<Spec>.mmd` (plain domain language using `GLOSSARY.md` terms for PR reviewers, not a TLA+/code transcription: pick the clearest Mermaid type/layout, split distinct journeys, distinguish happy vs failure/retry paths, and keep global invariants out of step boxes), and `<Spec>.png`/`.jpg` rendered via `yoke-ctl render-diagram`; `yoke-ctl check-tla` enforces their presence and SHA-256 parity before DoR (do not read/inspect rendered `.png`/`.jpg` images unless asked—verify via `.mmd` and CLI checks).
5. Sync `GLOSSARY.md` / `docs/adr/` in `worktree_path`, update `exploration.md`, checkpoint `sprint-state.md` (`phase: refine`), and output links to all produced or updated artifacts (spec, glossary/ADRs, any formal models/diagrams, and scratch files).

**Exit Gate (standalone)**: Present links to all produced artifacts and ask to **proceed to `arch-cyber-review`** or **return to `discover`**.
