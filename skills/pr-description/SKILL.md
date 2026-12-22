---
name: pr-description
description: "Phase 9 (PR Description): Generate concise, copyable bullet-point PR description explaining how the system changed, not what."
---

# PR Description

Role: **coordinating primary agent**.

## Inputs & Context

- Single feature commit (`git show HEAD`), `docs/specs/<slug>.md`, `docs/adr/`, `files/sprint-state.md` (confirmed intent).

## Rules

- **How the system changed, not what**: Describe behavioral shifts, new/altered seams, data/control flow, invariants, and architectural/security tradeoffs.
- **Forbidden**: File-by-file changelogs, line counts, "updated X.cs / added Y.dart" inventories.
- **Format**: Concise bullet points inside a copyable markdown code block.

## Process

1. Synthesize intent + commit diff + ADRs into 3–7 high-signal bullets grouped at most into **System Change** and **Verification**.
2. Output as a copyable markdown block.
3. Update `files/sprint-state.md` (`phase: pr-description`, `status: complete`).

## Exit Gate

Present copyable PR description. If user wants edits or earlier-phase rework, offer to **return to any prior phase**; otherwise sprint complete.
