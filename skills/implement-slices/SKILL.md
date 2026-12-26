---
name: implement-slices
description: "Phase 5 (Implement Vertical Slices): Execute spec slice graph in dependency order via implement-unit using Unit Context Packs and scope-change gates."
---

# Implement Vertical Slices

Execute the spec's vertical slices in dependency order on the active feature branch, keeping context clean per slice via **Unit Context Packs**.

## Inputs & Context

- `docs/specs/<slug>.md` (slice graph + agreed seams), optional linked tickets (issue tracker / Trello MCP / `docs/tickets`), `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session scratch `exploration.md` + `sprint-state.md`.

## Process

1. **Resolve Slice Order**: Order vertical slices (and any linked tracker or `docs/tickets` items) by `Blocked by:` edges so blockers land before dependents. Ensure the feature branch working tree is clean before execution (commit any pending `docs/specs/<slug>.md`, `GLOSSARY.md`, or `docs/adr/` updates as a `docs:` Conventional Commit so parallel worktrees inherit them).
2. **Assemble Unit Context Pack**: For each ready slice, package only the exact startup pointers for `implement-unit`:
   - Spec path + target slice ID & Acceptance Criteria (plus linked ticket ID if applicable).
   - Agreed public seam(s).
   - Resolved `exploration.md` path (no repository re-exploration).
   - `GLOSSARY.md` + only relevant `docs/adr/` paths.
   - Target touch set + verification commands.
   - `worktree_path` (when executing in a parallel worktree).
3. **Execute Slice (Delegated)**: Spawn a fresh-context `self` subagent with the **Unit Context Pack** to run `implement-unit` through Red → Green TDD, full verification, and an atomic Conventional Commit checkpoint. Run sequential/dependent slices directly on the active feature branch (`workspace: "inherit"`). For independent parallel tracks, use `parallel-worktree` to spawn one temporary worktree per slice, run each `self` subagent (`workspace: "inherit"`) scoped to its `worktree_path`, integrate green commits back onto the feature branch, clean up temporary worktrees (including on failure/escalation), and re-verify on the feature branch before unblocking dependents. Close or update the corresponding ticket if tracker-backed.
4. **Sync Model & Context**: Keep `GLOSSARY.md`, `docs/adr/`, and `exploration.md` (overwrite in place) updated if a slice surfaces new domain terms or constraints. Update `sprint-state.md` after each slice commit.
5. **Mid-Flight Scope Changes**: If the user introduces changes mid-phase, evaluate impact against completed and remaining slices in `sprint-state.md`, propose how to adapt (update pending slices, rework affected slice, or return to `refine` — options + **Preferred**), and update `docs/specs/<slug>.md` + `exploration.md` before continuing.

## Exit Gate

When standalone, summarize completed slice commits + test status and ask the user to **proceed to `review`** (or **return to `refine`** if scope shifted).
