# Yoke

Shared AI agent configuration — skills, instructions, and agents loaded automatically by GitHub Copilot via a symlink to `~/.copilot`.

## Contents

- `copilot-instructions.md` — Global coding standards and behaviour rules loaded into every Copilot conversation
- `skills/` — Custom skill definitions extending Copilot for project-specific workflows
- `agents/` — Custom agent definitions
- `scripts/` — Setup scripts for macOS and Windows

## Common Coding Standards

This repo is the single source of truth for coding standards. Standards defined here apply across all repositories unless a repo's `CLAUDE.md` explicitly overrides them.

| File                      | Scope         | Purpose                                                                                                              |
| ------------------------- | ------------- | -------------------------------------------------------------------------------------------------------------------- |
| `copilot-instructions.md` | All repos     | Global behaviour rules, response style, and repo-context loading instructions loaded into every Copilot conversation |
| `DOTNET.md`               | C#/.NET repos | Architecture patterns, language version, naming conventions, testing standards                                       |
| `FLUTTER.md`              | Flutter repos | State management, code style, widget conventions, testing standards                                                  |

`copilot-instructions.md` tells Copilot when to read `DOTNET.md` and `FLUTTER.md` — it reads the relevant file on-demand when the task involves that technology. Individual repos should **not** duplicate these standards in their `CLAUDE.md`; they should only add project-specific overrides or additions.

**Rule:** if a standard belongs to all projects of a given technology, it lives here. If it's specific to one repo, it lives in that repo's `CLAUDE.md`.

When creating a `CLAUDE.md` for a new repo, use the [`init-claude`](./skills/init-claude/SKILL.md) skill — it is aware of the common standards in this repo and will produce only the project-specific additions, avoiding duplication.

## Setup

### Prerequisites

- Git
- VS Code with GitHub Copilot extension
- **Windows only:** Developer Mode enabled (Settings → Update & Security → For developers) OR run as Administrator

### Installation

```bash
# Clone the repo (choose a permanent location — the symlink will point here)
git clone <repo-url> ~/repos/yoke
cd ~/repos/yoke
```

**macOS / Linux:**

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

**Windows (PowerShell):**

```powershell
.\scripts\setup.ps1
```

The script will:
1. Check if `~/.copilot` already exists
2. If it does, prompt you to choose: **backup and replace**, **migrate content**, or **exit**
3. Create a symlink: `~/.copilot` → this cloned repo

### Verify

```bash
# macOS / Linux
ls -la ~/.copilot

# Windows
Get-Item ~/.copilot | Select-Object Target
```

Open a new VS Code Copilot chat — instructions from `copilot-instructions.md` should appear in context.

## Per-Repo Documentation

Each service repository maintains its own:

| File             | Location  | Purpose                                                                  |
| ---------------- | --------- | ------------------------------------------------------------------------ |
| `CLAUDE.md`      | Repo root | Project-specific instructions (auto-loaded by Copilot)                   |
| `CONTEXT.md`     | Repo root | Domain glossary — canonical terms and language                           |
| `CONTEXT-MAP.md` | Repo root | Multi-context repos only — maps bounded contexts and their relationships |
| `docs/adr/`      | Repo      | Architectural Decision Records                                           |

`CLAUDE.md` is auto-loaded when the repo is in your workspace. `CONTEXT.md` and ADRs are read on-demand per the instructions in `copilot-instructions.md`.

## Contributing

**All changes go through the repo — no local edits to `~/.copilot`.**

1. Create a branch: `git checkout -b feature/my-change`
2. Make your changes (new skills, agent definitions, instruction updates)
3. Open a pull request with a description of what and why
4. Get a review before merging

### Experimenting

Want to try a new skill or tweak instructions? Same process — branch, experiment, PR when ready. The symlink means your local `~/.copilot` always reflects your current branch.