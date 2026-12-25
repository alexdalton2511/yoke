---
name: retro
description: "Retrospective: Extract patterns from session human-in-the-loop turns and propose concise, high-semantic-density updates to instructions or skills."
---

# Retrospective

Role: **coordinating primary agent**. Turn session friction and human steering into durable, minimal instruction/skill updates.

## Inputs & Context

- Current session's human-in-the-loop turns (corrections, repeated clarifications, mid-flight cancellations, rejected proposals, explicit preferences).
- Target files: `rules/*.md`, `instructions/*.md`, `skills/*/SKILL.md` (mirror changes between `rules/` and `instructions/` when updating shared standards).

## Process

1. **Mine Human Turns**: Scan session turns for:
   - Repeated corrections or missing invariants.
   - Ambiguities that required steering.
   - Workflows that drifted from intended engineering standards.
   - Skip one-off, task-specific, or already-enforced rules.
2. **Distill to Canonical Terms**: Compress each durable pattern into a single terse rule using high-semantic-density engineering terminology (e.g., *Idempotent Consumer*, *Domain-Driven Design*, *Entity*, *Value Object*, *Bounded Context*, *Tracer Bullet*, *Seam*, *Fail-Fast*).
3. **Propose Targeted Edits**: For each candidate, present:
   - **Signal**: brief quote/summary of the human-in-the-loop turn(s).
   - **Target**: exact instruction or skill file + section.
   - **Options**: 2–3 ways to encode (or skip) + **Preferred** diff (minimal lines, zero fluff).
4. **Apply Approved Only**: Edit only files/diffs explicitly approved by the user.

## Exit Gate

Present proposed updates and await user selection before mutating any instruction or skill file.
