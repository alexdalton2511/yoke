---
name: review
description: "Phase 6 (Code Review): Three-axis diff review against Standards & Smells, Spec & DoD, and Architecture & Cyber."
---

# Code Review

Compare `HEAD` against `<base>` (default `main`) inside `worktree_path` (from `sprint-state.md` or user) across three strictly separate axes so passing one never masks failing another.

1. **Pin Diff & Rules**: Verify `<base>` resolves and `git diff <base>...HEAD` is non-empty. Load matching stack rules (`rules/*.md` / `instructions/*`) for touched extensions and resolve originating spec/ticket (skip **Spec & DoD** if confirmed absent).
2. **Parallel Fresh-Context Subagents**: Dispatch three read-only `research` subagents with `<base>...HEAD`, `exploration.md`, and axis-specific pointers (no broad repo re-exploration):
   - **Standards & Smells**: Documented repo rules, `GLOSSARY.md`, and [smells.md](./references/smells.md) (including relocated complexity). Hard rule breaches vs labelled judgement heuristics; skip linter/formatter items.
   - **Spec & DoD**: Requirements, public seams, ACs, DoD, scope creep, and wrong behavior; quote spec lines per finding.
   - **Arch & Cyber**: `docs/adr/`, layer direction, thin-client boundary (no client joins, multi-call writes, or 1:1 `ApiClient`→`RemoteService` middle-man layers), restricted-resource parity (redact server-side on reads, never in UI; guard by-ID writes), AuthN/AuthZ, validation, injection/traversal, and PII/secrets/logging safety.
   - **Formal (`formal/` touched)**: Audit explicitly for (a) weakened invariants in the diff, (b) vacuous hypotheses or `axiom`/`sorry`, (c) `.tla`/`.mmd`/`.png` parity via `yoke-ctl check-tla` / `render-diagram --check` (do not read/inspect rendered images unless asked) plus plain-language `.mmd` readability for PR reviewers, and (d) model-to-code seam parity against C#/Dart.
3. **Report & Triage**: Emit separate `## Standards & Smells`, `## Spec & DoD`, and `## Arch & Cyber` sections (never merge or cross-rank). End with per-axis count + worst item and triage options (`fix` / `defer` / `reject`) + **Preferred**. In `mode: autonomous`, auto-fix hard rule/Spec/Arch-Cyber findings and clear smells. Checkpoint `sprint-state.md` (`phase: review`).

**Exit Gate (standalone)**: Ask to **proceed to `address-review`**, **skip to `pr-description`**, or **return to `implement-slices`**.
