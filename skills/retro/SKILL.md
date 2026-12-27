---
name: retro
description: "Retrospective: Turn session human-in-the-loop steering into deterministic checks first, or minimal scoped rule/skill updates."
---

# Retrospective

Encode repeated steering with maximum determinism and minimum prompt tokens.

1. **Isolate Muddy Context (If Long/Compacted)**: Do **not** self-summarize from memory. Extract **verbatim human turns** (from session transcript if available, else raw quotes) + touched files/commits, and delegate steps 2–5 to a fresh-context subagent (or write them to out-of-repo scratch for a fresh chat). Run inline for short, clean sessions.
2. **Mine & Filter**: Scan human-in-the-loop turns for repeated corrections, missing invariants, or workflow drift. Skip one-off fixes, existing checks, and defaults the model already obeys.
3. **Route (Highest Rung First)**:
   1. **Target-repo check (0 tokens)**: Linter/analyzer (`.editorconfig`, `Directory.Build.props`, `analysis_options.yaml`), architecture/convention test, or CI guard.
   2. **Yoke CLI (`tools/yoke_ctl.py` + tests)**: Deterministic validator/guard + one-line pointer in the owning rule/skill.
   3. **Project docs**: `GLOSSARY.md` (terms) or `docs/adr/` (settled trade-offs) for repo-specific steering.
   4. **Scoped prose (judgement only, narrowest trigger first)**: `skills/*/SKILL.md` (`on_demand`) → `rules/dotnet.md` or `rules/flutter.md` (`glob`) → `rules/global.md` (`always_on`, last resort; never edit `instructions/*.instructions.md`).
4. **Budget & Prune**: Run `python3 tools/yoke_ctl.py audit-repo --report` to check headroom. For prose edits, state why it cannot be mechanized and the net token delta (`bytes / 4`). Fold or delete obsolete/newly-mechanized prose to stay net-neutral or smaller. Flag `tools/context_benchmark.py` coverage for non-trivial `always_on`/`glob` additions.
5. **Propose**: Present **Signal**, **Rung & Target**, **Token Delta**, **Why Not Mechanized** (if prose), and 2–3 options + **Preferred** minimal diff.
6. **Apply Approved Only & Verify**: Edit approved items only. Run `python3 tools/yoke_ctl.py rules-sync` after `rules/*.md` edits; verify with `python3 tools/yoke_ctl.py audit-repo --report`, `python3 -m unittest discover -s tests -v`, and any affected target-repo checks.
