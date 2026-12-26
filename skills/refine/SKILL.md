---
name: refine
description: "Phase 2 (Refine): Synthesize/refine spec in docs/specs/, define vertical slices & test seams, and output copyable Acceptance Criteria."
---

# Refine

Synthesize discovery decisions into a durable spec, public test seams, and an ordered graph of vertical slices.

## Inputs & Context

- Read `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session scratch `exploration.md` + `sprint-state.md`. Read `exploration.md` first; run surgical lookups only if a specific seam fact is missing.

## Process

1. **Draft/Refine Spec**: Write or update `docs/specs/<slug>.md` using the `<spec-template>` below and canonical `GLOSSARY.md` terms. No stale file paths or implementation code (exception: decision-rich prototype snippets such as a state machine, reducer, schema, or type shape).
2. **Define Seams & Vertical Slices**:
   - Propose highest public test seams (prefer existing seams; ideal = 1).
   - Partition work into independent **tracer-bullet vertical slices** (narrow but complete end-to-end path across every layer, verifiable alone, sized for one self-contained implementation unit, prefactoring first) with explicit blocking edges. For wide mechanical refactors whose blast radius breaks thousands of call sites at once, sequence as **expand–contract** instead.
   - Frame any open slice or seam choices as proposals with options + **Preferred**.
   - In `mode: autonomous`, self-select **Preferred** seams/slices, record assumptions in `## Further Notes` and `sprint-state.md`, and advance.
3. **Generate Copyable Acceptance Criteria**: Emit a clean, human-readable markdown code block of Given/When/Then or checklist ACs ready to paste directly into a ticket.
4. **Maintain Model & Context**: Update `GLOSSARY.md` / `docs/adr/` if new terms or decisions emerged. Overwrite affected sections of `exploration.md` in place if new seams were identified.
5. **Checkpoint**: Update session scratch `sprint-state.md` (`phase: refine`, spec path, slice graph).

## Spec Template

```markdown
<spec-template>

## Problem Statement

Problem user faces, from user's perspective.

## Solution

Solution to the problem, from user's perspective.

## User Stories

Extensive numbered list covering all aspects of the feature:

1. As an <actor>, I want a <feature>, so that <benefit>

## Implementation Decisions

- Modules built/modified and interface changes
- Technical clarifications and architectural decisions
- Schema changes, API contracts, specific interactions

Do NOT include specific file paths or code snippets unless a prototype produced a decision-rich shape (state machine, reducer, schema, type contract); note it came from a prototype and trim to essential parts.

## Testing Decisions

- External behavior tested (no implementation details)
- Highest public seam(s) and modules under test
- Prior art (similar tests in repo)

## Vertical Slices

Ordered list of tracer-bullet slices (blockers first):

1. **<Slice Title>**
   - **Blocked by:** <slice number(s)/title(s), or "None (can start immediately)">
   - **Delivers:** <end-to-end behavior>
   - **Acceptance Criteria:**
     - [ ] Criterion 1
     - [ ] Criterion 2

## Out of Scope

Things explicitly excluded from this spec.

## Further Notes

Any additional context or open notes.

</spec-template>
```

## Exit Gate

When standalone, output the copyable AC block and ask the user to **proceed to `arch-cyber-review`** or **return to `discover`**.
