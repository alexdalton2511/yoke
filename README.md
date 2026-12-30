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

Regenerate or drift-check this image deterministically after editing [`assets/workflow-gates.mmd`](./assets/workflow-gates.mmd) (`yoke-ctl check-tla` also enforces equally named `<Spec>.tla` ↔ `<Spec>.mmd` ↔ `<Spec>.png`/`.jpg` presence and SHA-256 parity by default):

```bash
yoke-ctl render-diagram assets/workflow-gates.mmd --out assets/workflow-gates.png
yoke-ctl render-diagram assets/workflow-gates.mmd --out assets/workflow-gates.png --check
```
