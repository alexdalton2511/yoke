---
name: implement-unit
description: "Shared primitive: Execute one bounded work unit (vertical slice, bug fix, or review fix batch) via red-green TDD from a pre-loaded Unit Context Pack."
---

# Implement Unit

Execute a single bounded work unit from an explicit **Unit Context Pack** without broad codebase re-exploration. Typically executed by a fresh-context subagent returning only the commit SHA, verification summary, and any model/exploration updates so heavy file reads and test logs stay out of the coordinator context.

## Unit Context Pack (Load at Start)

Load only these inputs before writing tests or code:

1. **Target Contract**: Slice section & ACs in `docs/specs/<slug>.md` (or ticket), bug failing invariant + repro, or accepted review finding IDs.
2. **Agreed Public Seam(s)**: Exact boundary(ies) under test.
3. **Exploration Brief**: Resolved session scratch `exploration.md` path (authoritative map of modules, prior-art tests, and verification commands). If absent in a standalone session, read only the directly named target module and nearest prior-art test file.
4. **Domain & Decisions**: `GLOSSARY.md` (or relevant bounded-context glossary via `GLOSSARY-MAP.md`) + only `docs/adr/` files applicable to the touched area.
5. **Touch Set & Verification Commands**: Specific target source/test files and exact build/test/typecheck/lint/format commands.
6. **Working Directory (when parallel)**: Assigned `worktree_path` (`.worktrees/<unit-id>`) and temporary branch; perform all file reads, edits, verification commands, and commits strictly inside that worktree.

**Context Hygiene Rule**: Do NOT perform broad repository searches or inspect unrelated modules. Read only files in the unit's touch set.

## Process

1. **Branch Sanity**: Confirm git working tree (or assigned `worktree_path`) is on the target feature/fix or temporary worktree branch (never `main`) and free of unrelated uncommitted edits.
2. **Red → Green TDD Loop** (`tdd` skill, one behavior or invariant at a time):
   - Write one failing test at an agreed public seam using an independent expected value (no implementation-coupled mocks).
   - Write minimal code to pass.
   - Repeat until unit contract is satisfied. No speculative refactoring.
3. **Verify**: Run targeted tests, affected test suite, typecheck, and formatter/analyzer checks from `exploration.md` and repo rules.
4. **Commit Checkpoint**: Stage unit changes and create a Conventional Commit (`feat:` / `fix:` / `test:` / `refactor:`, subject `≤50` chars).

## Escalate / Re-plan If

Stop instead of crawling the codebase or improvising if:
- Agreed public seam does not exist or contradicts actual module boundaries.
- Satisfying the contract requires breaking a settled ADR or modifying out-of-scope slices.
- Unrelated baseline tests fail outside the unit's touch set.

## Output

Report commit SHA(s), worktree path/branch (if used), verification results, and any new domain term or seam constraint requiring `GLOSSARY.md` or `exploration.md` updates.
