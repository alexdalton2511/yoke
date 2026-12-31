---
name: implement-unit
description: "Shared primitive: Execute one bounded work unit (vertical slice, bug fix, or review fix batch) via red-green TDD from a pre-loaded Unit Context Pack."
---

# Implement Unit

Execute one bounded work unit strictly from its **Unit Context Pack** (no broad repo searches or unrelated file reads).

## Load at Start
1. Target contract (slice ACs, bug invariant + repro, or accepted review finding IDs).
2. Agreed public seam(s).
3. `exploration.md` path (if standalone and absent, read only the named target module and nearest prior-art test).
4. `GLOSSARY.md` + relevant `docs/adr/` files.
5. Touch set + verification commands.
6. Assigned `worktree_path` (sprint or parallel worktree; keep all reads, edits, checks, and commits inside it).

## Process
1. Verify branch sanity (`yoke-ctl branch-guard --repo <worktree_path> --allow-dirty` or assigned parallel worktree branch; never `main`).
2. Run **Red → Green TDD** (`tdd` skill): one failing test at an agreed seam with an independent oracle, then minimal code. No speculative refactoring.
3. Run targeted tests, affected suite, typecheck, and formatter/analyzer checks. If the touch set changes behaviour covered by an existing `formal/` model (including via `/bug`), update the model/proof and run `check-tla` / `check-lean` alongside tests so models never drift from code.
4. Validate commit message (`yoke-ctl validate-commit`) and create an atomic Conventional Commit.

**Escalate / Re-plan If**: Agreed seam contradicts module boundaries, contract violates a settled ADR or out-of-scope slice, or unrelated baseline tests fail.

**Output**: Commit SHA(s), worktree path/branch (if used), verification summary, and any `GLOSSARY.md` / `exploration.md` updates needed.
