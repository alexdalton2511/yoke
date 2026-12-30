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

Regenerate this image deterministically after editing the Mermaid source in [`assets/workflow-gates.mmd`](./assets/workflow-gates.mmd):

```bash
yoke-ctl render-diagram assets/workflow-gates.mmd --out assets/workflow-gates.png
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
