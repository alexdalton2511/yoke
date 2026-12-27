---
name: address-review
description: "Phase 7 (Address Code Review Feedback): Resolve accepted review findings via TDD and re-verify DoD."
---

# Address Code Review Feedback

1. **Confirm Scope**: For ambiguous fix options, present options + **Preferred** before editing (auto-pick **Preferred** in `mode: autonomous`).
2. **Apply via `implement-unit`**: Build a **Unit Context Pack** (accepted findings, spec/ADR pointers, `exploration.md`) and always spawn fresh-context `self` subagent(s) (`workspace: "inherit"`)—never apply review fixes inline (even minor polish) unless the user explicitly asks. Use `parallel-worktree` only for disjoint parallel batches; integrate, clean up, and re-verify on the feature branch.
3. **Sync & Checkpoint**: Update `GLOSSARY.md`, `docs/adr/`, `exploration.md`, and `sprint-state.md` (`phase: address-review`) if terms or boundaries changed.

**Exit Gate (standalone)**: Report resolved findings + green checks and ask to **proceed to `pr-description`** or **return to `review`**.
