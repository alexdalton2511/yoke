---
name: sprint
description: "Orchestrator: Sequence phases 1-9 automatically with exploration handoff, mid-flight steering, and phase backtracking."
---

# Sprint Orchestrator

Role: **coordinating primary agent**. Execute phases 1–9 in order while protecting primary context via sub-agent delegation and `files/exploration.md`.

## Phase Chain

1. `discover` → 2. `refine` → 3. `arch-cyber-review` → 4. `dor-dod` → 5. `implement-slices` → 6. `review` → 7. `address-review` → 8. `squash-commit` → 9. `pr-description` → (optional) `retro`

## Orchestration Rules

- **State & Backtracking**: Maintain `files/sprint-state.md` (current phase, `<slug>`, `<base>`, confirmed intent, slice graph, review status). User may jump back to any prior phase at any time; resume forward from that phase, invalidating only downstream artifacts affected by the change.
- **Exploration Handoff**: Maintain `files/exploration.md` across all phases as the single drop-in replacement for sub-agent exploration.
- **Domain Model**: Continuously read and update `GLOSSARY.md` (or `GLOSSARY-MAP.md`) and `docs/adr/` across phases.
- **Proposal Framing**: Frame every user question as options + ≥1 **Preferred** option.
- **Automatic Sequencing vs Human Gates**:
  - Auto-advance between phases when no ambiguity or risk exists.
  - **Always pause** for user input on: Discovery proposals, `dor-dod` intent confirmation (≤15 words), conflicting mid-flight changes during `implement-slices` (propose cancelling conflicting sub-agent), and ambiguous review triage.
- **Mid-Flight Steering**: While `implement-slices` sub-agents run in background worktrees, accept queued user changes, detect conflicts against in-flight slices, propose cancellation of conflicting sub-agents, and re-dispatch cleanly.
