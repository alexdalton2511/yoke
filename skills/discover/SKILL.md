---
name: discover
description: "Phase 1 (Discovery): Brief intake, bounded exploration brief, proposal-framed Q&A, constraints, tradeoffs, scope, and domain glossary initialization."
---

# Discovery

1. **Intake, Pull `main` & Worktree**: Pull latest `main` and create a dedicated worktree `~/.local/share/yoke/worktrees/<repo>/<slug>` on `<type>/<slug>` based on `main` via `yoke-ctl worktree --repo . create <type>/<slug>` (unless already inside a dedicated non-`main` worktree for this task). Record `worktree_path`, `branch`, `base: main`, and `base_sha` in `sprint-state.md`. Read `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` from `worktree_path`.
2. **Exploration Brief**: If `exploration.md` is missing/stale, delegate multi-module mapping inside `worktree_path` to parallel read-only `research` subagents and wait reactively. Write `exploration.md` out of repo (`/tmp/<repo>-<slug>/exploration.md`) and verify with `yoke-ctl validate-exploration <path>` (`≤120` lines; `Modules & Entrypoints`, `Public Seams & Prior Art`, `Invariants & Constraints`, `Verification Commands`).
3. **Proposal Q&A**: Frame ambiguities as 2–3 options with ≥1 **Preferred** rationale (preserve existing UX and established repo frameworks/libraries unless asked otherwise). In `mode: autonomous`, pick **Preferred**, log in `sprint-state.md`, and advance.
4. **Lock Model & Checkpoint**: Keep all repo edits inside `worktree_path` (never edit on `main`). Update `GLOSSARY.md` / `docs/adr/` in `worktree_path` as decisions crystallize and checkpoint `sprint-state.md` (`phase: discover`).

**Exit Gate (standalone)**: Summarize scope, constraints, tradeoffs, worktree path, and exploration status; ask to **proceed to `refine`**.
