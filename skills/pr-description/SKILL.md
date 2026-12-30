---
name: pr-description
description: "Phase 8 (PR Description): Generate a Conventional Commit PR title and concise, copyable PR description focused on why the change is needed, with brief high-signal highlights of the approach."
---

# PR Description

1. Verify clean branch state via `yoke-ctl worktree --repo . verify-clean` and confirm DoD checks are green.
2. Draft a Conventional Commit PR title (`yoke-ctl validate-commit "<title>"`, `≤50` chars) and a copyable markdown description grouped into **Why**, **Approach** (optional, 1–3 bullets), and **Verification**:
   - **Why (primary)**: Explain the problem, user or operational impact, and constraints or tradeoffs motivating the change (draw from confirmed intent, spec, or ADRs when present).
   - **Approach (secondary, 1–3 bullets max)**: Include only high-level, high-signal behavioral shifts or architectural seams that orient the reviewer; never write file-by-file changelogs, line counts, or diff walkthroughs.
   - **Verification**: Briefly note the checks or tests confirming the change works.
   - **Behavioural guarantees (when `formal/` is touched)**: Add a concise block with (a) links/embeds by path to the committed `<Spec>.png`/`.jpg` diagram(s), each framed with a plain-language heading and one-sentence takeaway of the guarantee shown (omit inline Mermaid source code—keep `.mmd` in the diff; do not inspect rendered images), and/or Lean theorem list, (b) TLC/Lean verification summary (states/distinct/depth or `0 sorry/axiom`), (c) hazards ruled out and open hazards written in plain language (user/operational scenario + impact; split bugs-to-fix vs accepted trade-offs; keep code symbols in the seam table), and (d) a compact model-to-code seam-audit table.
3. Checkpoint `sprint-state.md` (`phase: pr-description`, `pr_title`, `status: complete`) if active.

**Exit Gate**: Present title + description block; when inside `sprint`/`auto-sprint`, hand off to `publish-pr`.
