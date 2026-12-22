---
name: implement-unit
description: "Shared primitive: Execute one work unit (vertical slice or bug fix) in an isolated git worktree using red-green TDD and exploration handoff."
---

# Implement Unit

Role: **fresh-context implementer sub-agent** (or single-unit delegate invoked by `implement-slices` / `bug`).

## Inputs (Sparse Context Pointers)

- **Target contract**: slice ID in `docs/specs/<slug>.md` OR bug repro + failing invariant.
- **Agreed seam(s)**: public boundary(ies) under test.
- **Exploration handoff**: session `files/exploration.md` (**drop-in replacement; do NOT re-explore repo**).
- **Domain & decisions**: `GLOSSARY.md` (or `GLOSSARY-MAP.md`) + relevant `docs/adr/`.

## Process

1. **Worktree Isolation**: Verify worktree is branched from target integration/feature branch; reset onto it if stale.
2. **Red → Green TDD Loop** (one slice/invariant at a time):
   - Write one failing test at an agreed public seam (independent expected value; no implementation-coupled mocks).
   - Write minimal code to pass.
   - Repeat until unit contract is satisfied. No speculative refactoring.
3. **Verify**: Run targeted tests, full affected suite, typecheck, and lint.
4. **Commit**: Commit worktree changes with a Conventional Commit (`feat:` / `fix:` / `test:` / `refactor:`).

## Output

Return worktree branch/commit SHA + verification summary for primary agent merge.
