---
name: review
description: "Phase 6 (Code Review): Three-axis diff review against Standards & Smells, Spec & DoD, and Architecture & Cyber."
---

# Code Review

Three-axis diff review comparing `HEAD` against a fixed base ref, keeping axes strictly separate so passing one axis never masks failing another.

## Inputs & Context

- **Base ref (`<base>`)**: From session scratch `sprint-state.md`, or user-supplied fixed point (branch, tag, commit SHA, `main`, `HEAD~N`). When standalone and omitted, ask.
- **Context pointers**: `git diff <base>...HEAD`, `git log <base>..HEAD --oneline`, originating spec/ticket (`docs/specs/<slug>.md`, commit issue references, passed path, or `docs/tickets/`), repo standards (`rules/*.md`, `instructions/*`, `AGENTS.md`, `GEMINI.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`), `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session scratch `exploration.md` (if present).

## Process

1. **Pin Diff & Sources**:
   - Confirm `<base>` resolves (`git rev-parse <base>`) and verify `git diff <base>...HEAD` is non-empty (fail fast on bad ref or empty diff).
   - Explicitly load matching language standards (`rules/*.md` / `instructions/*`, including glob-triggered plugin rules for touched file extensions) so rules are in context even after compaction.
   - Resolve originating spec or ticket. When standalone and none is found, ask the user; if confirmed absent, mark **Spec & DoD** skipped.
2. **Evaluate Three Independent Axes (Parallel Fresh-Context Subagents)**: Dispatch three parallel read-only `research` subagents — one per axis — passing `<base>...HEAD`, `exploration.md`, and axis-specific pointers (each subagent explicitly loads matching language rules for touched extensions; forbid broad repo re-exploration):
   - **Standards & Smells Reviewer**: Checks diff against documented repo coding standards, `GLOSSARY.md` vocabulary, and [smells.md](./references/smells.md), including relocated complexity (imperative state machines or parameter-threaded micro-helpers moved into ViewModels instead of simplified into **Rich Domain Models**). Distinguishes hard standard violations from judgement calls; documented repo standards override baseline smells; skips linter/formatter-enforced items.
   - **Spec & DoD Reviewer**: Checks diff against spec/ticket requirements, agreed public seams, ACs, and DoD (missing or partial requirements, unrequested behavior/scope creep, wrong behavior). Quotes spec lines for each finding.
   - **Arch & Cyber Reviewer**: Checks diff against `docs/adr/`, layer/dependency direction, and security boundaries (AuthN/AuthZ, input validation, injection/traversal surfaces, PII/secrets/logging safety).
3. **Report Separately & Triage**:
   - Present findings under separate `## Standards & Smells`, `## Spec & DoD`, and `## Arch & Cyber` headings. Never merge or cross-rank findings across axes.
   - End with a one-line summary of finding counts and worst issue *within each axis*, then propose triage (`fix` vs `defer` vs `reject`) with options + **Preferred**.
   - In `mode: autonomous`, auto-triage (`fix` all hard standard violations, Spec & DoD gaps, Arch & Cyber findings, and clear smells; `defer`/`reject` only minor judgement calls and record rationale in `sprint-state.md`) and advance.
4. **Checkpoint**: If session scratch `sprint-state.md` is active, save review findings (`phase: review`).

## Exit Gate

When standalone, ask the user to **proceed to `address-review`** (or skip to `pr-description` if zero actionable findings, or **return to `implement-slices`**).
