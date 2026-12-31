---
name: implement-slices
description: "Phase 5 (Implement Vertical Slices): Execute spec slice graph in dependency order via implement-unit using Unit Context Packs and scope-change gates."
---

# Implement Vertical Slices

1. **Order & Clean Tree**: Compute execution waves with `yoke-ctl slice-order docs/specs/<slug>.md` and verify cleanliness via `yoke-ctl branch-guard --repo <worktree_path>` (commit pending docs/specs first so parallel worktrees inherit them).
2. **Unit Context Pack**: For each ready slice, supply only: spec path + slice ID/ACs (plus ticket ID if any), agreed seam(s), `exploration.md` path, `GLOSSARY.md` + relevant `docs/adr/`, touch set + verification commands, and `worktree_path` (sprint worktree for sequential slices, spawned parallel worktree for parallel waves). When formal verification triggers, prove pure invariants in stdlib-only Lean 4 (`yoke-ctl check-lean`, zero `sorry`/`axiom`), include formal check commands in the pack, and require ≥1 conformance/trace-replay test per modelled guard or counterexample.
3. **Execute (Delegated)**: Always spawn fresh-context `self` subagents running `implement-unit` (`workspace: "inherit"`)—never implement slices inline (even if sequential, small, or hitting sandbox retries) unless the user explicitly asks. Run sequential slices in the sprint worktree. For parallel wave slices, use `parallel-worktree` with `--repo <worktree_path>` (`spawn` → scoped execution → `integrate` → `cleanup` → re-verify in `<worktree_path>`).
4. **Sync & Scope Changes**: Update `GLOSSARY.md`, `docs/adr/`, `exploration.md`, and `sprint-state.md` after each commit. On mid-flight scope changes, propose options + **Preferred** against completed/pending slices before continuing.

**Exit Gate (standalone)**: Summarize slice commits + verification and ask to **proceed to `review`** (or **return to `refine`**).
