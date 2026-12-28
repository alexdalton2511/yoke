---
name: discover
description: "Phase 1 (Discovery): Brief intake, bounded exploration brief, proposal-framed Q&A, constraints, tradeoffs, scope, and domain glossary initialization."
---

# Discovery

1. **Intake & Base Sync**: Read `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/`. If on `main`, run `git fetch origin main` before exploring.
2. **Exploration Brief**: If `exploration.md` is missing/stale, delegate multi-module mapping to parallel read-only `research` subagents and wait reactively. Write `exploration.md` out of repo and verify with `python3 tools/yoke_ctl.py validate-exploration <path>` (`≤120` lines; `Modules & Entrypoints`, `Public Seams & Prior Art`, `Invariants & Constraints`, `Verification Commands`).
3. **Proposal Q&A**: Frame ambiguities as 2–3 options with ≥1 **Preferred** rationale (preserve existing UX and established repo frameworks/libraries unless asked otherwise). In `mode: autonomous`, pick **Preferred**, log in `sprint-state.md`, and advance.
4. **Lock Model & Branch**: Before the first repo edit, checkout `<type>/<slug>` from `origin/main` if on `main`. Update `GLOSSARY.md` / `docs/adr/` as decisions crystallize and checkpoint `sprint-state.md` (`phase: discover`).

**Exit Gate (standalone)**: Summarize scope, constraints, tradeoffs, and exploration status; ask to **proceed to `refine`**.
