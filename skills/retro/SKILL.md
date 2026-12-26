---
name: retro
description: "Retrospective: Extract patterns from session human-in-the-loop turns and propose concise, high-semantic-density updates to instructions or skills."
---

# Retrospective

1. **Mine Turns**: Scan human-in-the-loop turns for repeated corrections, missing invariants, or workflow drift. Skip one-off or already-enforced rules.
2. **Compress**: Distill each durable pattern into one terse rule using canonical terms (or, better, an executable check/lint/test).
3. **Propose**: Present **Signal**, **Target** (`rules/*.md` or `skills/*/SKILL.md`; run `python3 tools/yoke_ctl.py rules-sync` after rule edits), and 2–3 options + **Preferred** minimal diff.
4. **Apply Approved Only**: Edit only user-approved items and verify with `python3 tools/yoke_ctl.py audit-repo`.
