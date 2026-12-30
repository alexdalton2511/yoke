# ⚓ Yoke

Personal agentic steering toolkit for VS Code + GitHub Copilot, Antigravity plugins, executable workflow validation (`tools/yoke_ctl.py`), and local-LLM hosting.

## Contents

- [`rules/`](./rules) — Canonical Antigravity rules (`global.md`, `dotnet.md`, `flutter.md`) holding only non-mechanizable judgement and workflow guidance.
- [`instructions/`](./instructions) — Generated GitHub Copilot projections compiled from `rules/` by `yoke-ctl rules-sync`.
- [`skills/`](./skills) — Compact workflow skills (`sprint`, `auto-sprint`, `discover`, `refine`, `arch-cyber-review`, `dor-dod`, `implement-slices`, `implement-unit`, `parallel-worktree`, `review`, `address-review`, `pr-description`, `publish-pr`, `bug`, `tdd`, `domain-modelling`, `retro`, `trello-cards`).
- [`tools/yoke_ctl.py`](./tools/yoke_ctl.py) — Stdlib Python CLI replacing prose validation checklists (rule sync, Conventional Commits, intent word limit, glossary/ADR validation, exploration brief, spec/DAG slice ordering, Fibonacci Trello titles, git branch/worktree primitives, `check-tla`/`check-lean` formal checks, deterministic `render-diagram` Mermaid→PNG/JPEG, and repo audit).
- [`tools/context_benchmark.py`](./tools/context_benchmark.py) — Empirical context-budget ledger and deterministic ablation grader.
- [`scripts/`](./scripts) — Symlink setup scripts (`setup-copilot.{sh,ps1}`, `setup-antigravity.{sh,ps1}`) and opt-in formal toolchain installer (`install-formal-tools.sh`).
- [`docker-compose.yml`](./docker-compose.yml) / [`config.yaml`](./config.yaml) — Local `llama-swap` hosting.

## Setup & Verification

```bash
# Sync generated Copilot instructions and run full checks
yoke-ctl rules-sync
yoke-ctl audit-repo
python3 -m unittest discover -s tests -v

# Link into ~/.copilot or ~/.gemini/config/plugins/yoke and ~/.local/bin/yoke-ctl
./scripts/setup-copilot.sh
./scripts/setup-antigravity.sh

# Optional: install TLC, Lean 4 (elan), and pinned mermaid.min.js for render-diagram
./scripts/install-formal-tools.sh
```

## Workflow & Conditional Gates

The diagram below maps every Yoke entry point (`/sprint`, `/auto-sprint`, `/bug`, and ad-hoc edits), every interactive vs autonomous gate, and every conditional formal verification (`TLA+` / `Lean 4`) branch.

![Yoke workflow and conditional gates](./assets/workflow-gates.png)

Regenerate this image deterministically after editing the Mermaid block below:

```bash
yoke-ctl render-diagram README.md --out assets/workflow-gates.png
```

```mermaid
flowchart TD
    %% Entry points
    E_SPRINT(["/sprint (mode: interactive)"])
    E_AUTO(["/auto-sprint (mode: autonomous)"])
    E_BUG(["/bug (2-gate surgical fix)"])
    E_ADHOC(["Ad-hoc edit (rules only)"])

    %% Ad-hoc bypass
    E_ADHOC --> ADHOC_WARN["Rules only (global + stack rules) - NO formal trigger or review gates"]

    %% Bug fast-path
    E_BUG --> BUG_G1["Bug Gate 1: Triage, exploration.md, validate-intent (<=15w)"]
    BUG_G1 --> BUG_ESC{"Missing domain model, arch flaw, or >1 slice?"}
    BUG_ESC -- "Yes: escalate" --> P2
    BUG_ESC -- "No: user confirms" --> BUG_G2["Bug Gate 2: branch-guard, checkout fix/slug, build Unit Context Pack"]
    BUG_G2 --> UNIT

    %% Sprint Phase 1: Discover
    E_SPRINT --> P1["Phase 1: discover - read GLOSSARY + ADRs, fetch origin/main, research subagents, validate-exploration"]
    E_AUTO --> P1
    P1 --> G_DISC{"Mode?"}
    G_DISC -- "interactive" --> G_DISC_H["Human Gate: review 2-3 options + Preferred"]
    G_DISC -- "autonomous" --> G_DISC_A["Auto-pick Preferred, log in sprint-state.md"]
    G_DISC_H --> P2
    G_DISC_A --> P2

    %% Sprint Phase 2: Refine + Formal Trigger
    P2["Phase 2: refine - write docs/specs/slug.md, validate-spec, slice-order"]
    P2 --> G_FORMAL{"Formal Trigger Check (prose in refine)"}

    G_FORMAL -- "Concurrency, locks, If-Match retries, API hand-offs, lazy/bg transitions, crash-resumable migrations" --> F_TLA["Draft formal/tla/*.tla + .cfg, pass yoke-ctl check-tla, render stateDiagram-v2"]
    G_FORMAL -- "Crown-jewel pure invariants: privacy/redaction, calendar math, reconciliation, partitions" --> F_LEAN_PLAN["Flag Lean 4 stdlib-only proof (no Mathlib) for implement-slices"]
    G_FORMAL -- "Defaults, copy, regex/slugs, DTO/REPR wiring, .NET runtime seams" --> F_SKIP["Skip formal models - keep in unit + ArchitectureAndConventionTests"]

    F_TLA --> P3
    F_LEAN_PLAN --> P3
    F_SKIP --> P3

    %% Sprint Phase 3: Arch + Cyber Review
    P3["Phase 3: arch-cyber-review - audit ADRs, seams, thin-client, AuthN/AuthZ, redaction"]
    P3 --> G_ARCH_F{"Spec hit formal trigger?"}
    G_ARCH_F -- "Yes" --> ARCH_TLA["Require passing check-tla; review concurrency, retry, crash, privacy invariants + hazards"]
    G_ARCH_F -- "No" --> G_BLOCK
    ARCH_TLA --> G_BLOCK{"Hard blocker: ADR/GLOSSARY clash, failing main baseline, destructive schema, blocked secret?"}
    G_BLOCK -- "Yes (auto-sprint)" --> HALT(["HALT: cleanup worktrees, switch to mode: interactive"])
    G_BLOCK -- "No" --> P4

    %% Sprint Phase 4: DoR + DoD
    P4["Phase 4: dor-dod - verify DoR, establish DoD, validate-intent (<=15 words)"]
    P4 --> G_DOR_F{"Formal verification triggered?"}
    G_DOR_F -- "Yes" --> DOR_F["DoR: check-tla green + reviewed statechart/invariants; DoD: check-tla/check-lean + conformance tests"]
    G_DOR_F -- "No" --> DOR_STD["Standard DoR + DoD (TDD, build/lint/format, review, Conventional Commits)"]
    DOR_F --> G_INTENT{"Mode?"}
    DOR_STD --> G_INTENT
    G_INTENT -- "interactive" --> G_INTENT_H["Mandatory Human Gate: confirm 1-sentence intent"]
    G_INTENT -- "autonomous (DoR pass)" --> P5
    G_INTENT_H --> P5

    %% Sprint Phase 5: Implement Slices
    P5["Phase 5: implement-slices - slice-order waves, branch-guard (never main)"]
    P5 --> G_WAVE{"Parallel wave (>1 independent slice)?"}
    G_WAVE -- "Yes" --> WT_SPAWN["parallel-worktree: spawn .worktrees/unit-id"]
    G_WAVE -- "No (sequential)" --> PACK["Build Unit Context Pack (spec, seams, exploration, glossary/ADRs, checks)"]
    WT_SPAWN --> PACK

    PACK --> G_IMP_F{"Formal verification triggered?"}
    G_IMP_F -- "Yes" --> IMP_F["Add Lean 4 proof (check-lean, 0 sorry/axiom), formal check cmds, >=1 conformance/trace-replay test per guard/counterexample"]
    G_IMP_F -- "No" --> UNIT
    IMP_F --> UNIT

    %% Shared Primitive: implement-unit + tdd
    UNIT["implement-unit (fresh self subagent): branch-guard -> tdd red-green -> build/test/format -> validate-commit"]
    UNIT --> G_WT_INT{"Used parallel-worktree?"}
    G_WT_INT -- "Yes" --> WT_INT["parallel-worktree: integrate (cherry-pick) -> cleanup -> re-verify on branch"]
    G_WT_INT -- "No" --> G_SCOPE
    WT_INT --> G_SCOPE{"Mid-flight scope change or backtrack?"}
    G_SCOPE -- "Yes (max 1 in auto-sprint)" --> P2
    G_SCOPE -- "No (all waves done)" --> P6

    %% Sprint Phase 6: Code Review
    P6["Phase 6: review - pin git diff base...HEAD, dispatch 3 parallel read-only research subagents"]
    P6 --> R1["Axis 1: Standards & Smells (rules, GLOSSARY, smells.md)"]
    P6 --> R2["Axis 2: Spec & DoD (ACs, seams, scope creep)"]
    P6 --> R3["Axis 3: Arch & Cyber (ADRs, thin-client, parity, security)"]
    P6 --> G_REV_F{"formal/ files in git diff?"}
    G_REV_F -- "Yes" --> R4["Formal Audit: weakened invariants, vacuous hypotheses or axiom/sorry, model-to-code seam parity"]
    G_REV_F -- "No (blind spot if modelled C#/Dart changed without formal/)" --> R_JOIN
    R1 --> R_JOIN["Merge per-axis report + triage (fix / defer / reject)"]
    R2 --> R_JOIN
    R3 --> R_JOIN
    R4 --> R_JOIN

    R_JOIN --> G_TRIAGE{"Accepted findings to fix?"}
    G_TRIAGE -- "Yes (max 2 cycles in auto-sprint)" --> P7["Phase 7: address-review - fresh self subagent via implement-unit"]
    P7 --> P6
    G_TRIAGE -- "No (clean or all deferred/rejected)" --> P8

    %% Sprint Phase 8: PR Description
    P8["Phase 8: pr-description - verify-clean, validate-commit title (<=50 chars), draft Why/Approach/Verification"]
    P8 --> G_PR_F{"formal/ files touched?"}
    G_PR_F -- "Yes" --> PR_F["Emit Behavioural guarantees: diagram PNG/JPEG + Mermaid/theorems, TLC/Lean metrics, hazards, seam-audit table"]
    G_PR_F -- "No" --> G_PUB
    PR_F --> G_PUB{"Publish PR?"}

    %% Publish PR + Retro
    G_PUB -- "No (stop after description)" --> DONE(["Done: copyable PR description"])
    G_PUB -- "Yes (interactive)" --> PUB_H["Human Gate: confirm branch, target main, title, body"]
    G_PUB -- "Yes (autonomous)" --> PUB_PUSH
    PUB_H --> PUB_PUSH["publish-pr: verify-clean, git push -u origin branch (never main), gh pr create/edit (never merge)"]
    PUB_PUSH --> RETRO(["Optional: /retro -> encode steering into yoke-ctl checks or minimal rule/skill updates"])
```

### Quick Gate Matrix (When Formal Actions Fire vs Skip)

| Phase / Skill                    | Gate Condition                                                                                                              | Action When True                                                                                                                                                        | Action When False                                                   |
| :------------------------------- | :-------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------ |
| `refine`                         | Spec touches concurrency/locks/retries/hand-offs/lazy transitions/migrations (TLA+) or crown-jewel pure invariants (Lean 4) | Draft `formal/tla/*.tla` + pass `check-tla` + render statechart PNG/JPEG; plan Lean 4 proofs                                                                            | Keep all checks in xUnit / Flutter tests & architecture tests       |
| `arch-cyber-review`              | Spec hit formal trigger                                                                                                     | Require green `check-tla`; audit invariants & documented hazards                                                                                                        | Standard architecture & cyber review only                           |
| `dor-dod`                        | Formal verification triggered                                                                                               | Add `check-tla` + statechart review to DoR; add `check-tla`/`check-lean` + conformance tests to DoD                                                                     | Standard DoR/DoD checklist only                                     |
| `implement-slices`               | Formal verification triggered                                                                                               | Prove pure invariants in stdlib-only Lean 4 (`check-lean`), pass check commands in Unit Context Pack, require ≥1 conformance/trace-replay test per guard/counterexample | Standard TDD slice execution only                                   |
| `bug` / `implement-unit` / `tdd` | *(No formal gate currently)*                                                                                                | N/A — follows standard red-green TDD unless Unit Context Pack explicitly includes formal commands                                                                       | Standard TDD loop (blind spot if fixing a modelled seam via `/bug`) |
| `review`                         | `formal/` files appear in `git diff`                                                                                        | Audit for weakened invariants, vacuous hypotheses / `sorry` / `axiom`, and model-to-code seam parity                                                                    | 3 standard review axes only                                         |
| `pr-description`                 | `formal/` files appear in diff                                                                                              | Include **Behavioural guarantees** block (rendered diagram PNG/JPEG + Mermaid/theorems, metrics, hazards, seam-audit table)                                             | Emit **Why**, **Approach**, **Verification** only                   |
