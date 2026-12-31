---
name: dor-dod
description: "Phase 4 (DoR + DoD): Agree Definition of Ready & Definition of Done, and confirm human intent in minimal words."
---

# DoR + DoD

1. **Verify DoR**: Spec hardened with no open ambiguities; vertical slices, blockers, and test seams agreed; `exploration.md` complete; feature worktree, branch, and `<base>` identified.
2. **Establish DoD**: Propose checklist (TDD slice tests, typecheck/lint/format/build green, review findings resolved, `GLOSSARY.md`/`docs/adr/` current, clean worktree branch with Conventional Commits). Add scope-specific gates as options + **Preferred**. When formal verification triggers, DoR requires passing `check-tla` + reviewed statechart/invariants, and DoD requires passing `check-tla`/`check-lean` + conformance tests.
3. **Confirm Intent (Mandatory Human Gate)**: Write a 1-sentence intent (`≤15` words) and validate with `yoke-ctl validate-intent "<intent>"`. Checkpoint `sprint-state.md` (`phase: dor-dod`).

**Exit Gate**: Pause for confirmation in `mode: interactive`. In `mode: autonomous`, auto-proceed to `implement-slices` if DoR passes (halt if DoR fails).
