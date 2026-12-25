# ⚓ Yoke

**A personal steering repo for VS Code + GitHub Copilot setup.**

Yoke is where my global VS Code tasks, Copilot skills, Copilot instructions, and local-LLM glue code live. It is not a product, a framework, or a team standard. It is one person's toolkit, made public in case any piece of it is useful to borrow.

The name is a reference to the multi-repo workspace harness it sits on top of: a standing planning environment that spawns scoped implementation environments on demand.

---

## 🚀 What It Actually Contains

- **Copilot configuration** — `copilot-instructions.md` and the [`instructions/`](./instructions) and [`skills/`](./skills) folders that GitHub Copilot loads via symlinks inside `~/.copilot`.
- **Antigravity plugin configuration** — [`plugin.json`](./plugin.json), [`rules/`](./rules) (using Antigravity `trigger` / `globs` frontmatter to mirror `instructions/`), and [`skills/`](./skills) symlinked into `~/.gemini/config/plugins/yoke`.
- **VS Code automation** — shared tasks, scripts, and setup helpers under [`scripts/`](./scripts).
- **Git worktree helpers** — `Git: Create Worktree from File` and `Git: Remove Worktree` tasks that manage scoped branches + worktrees across sibling repositories.
- **Local model hosting** — a [`docker-compose.yml`](./docker-compose.yml) running [llama-swap](https://github.com/mostlygeek/llama-swap) plus a [`config.yaml`](./config.yaml) for model selection.
- **Room for more services** — today it is mostly LLMs; tomorrow it might be Portainer, or whatever else I am debugging.

---

## ⚙️ Getting It Working

There are three setup scripts. Run the ones you need:

| Script                                                                                                | What It Does                                                                                                   | Heads Up                                                                 |
| ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| [`setup-copilot.sh`](./scripts/setup-copilot.sh) / [`setup-copilot.ps1`](./scripts/setup-copilot.ps1) | Symlinks `~/.copilot/skills`, `~/.copilot/instructions`, and `~/.copilot/copilot-instructions.md` to this repo | Backs up any existing files with those names. Read the script first.     |
| [`setup-antigravity.sh`](./scripts/setup-antigravity.sh) / [`setup-antigravity.ps1`](./scripts/setup-antigravity.ps1) | Symlinks `plugin.json`, `skills`, and `rules` into `~/.gemini/config/plugins/yoke`                             | Backs up any existing files with those names. Read the script first.     |
| [`setup-vsc.sh`](./scripts/setup-vsc.sh) / [`setup-vsc.ps1`](./scripts/setup-vsc.ps1)                 | Symlinks `~/.config/Code/User/tasks.json` and `~/.config/Code/User/scripts` to this repo                       | Behavior depends on what the script currently configures; read it first. |

Prerequisites:

- Git
- VS Code with the GitHub Copilot extension
- On Windows: Developer Mode enabled, or run PowerShell as Administrator

Clone somewhere permanent — the symlink will point there:

```bash
git clone <repo-url> ~/repos/yoke
cd ~/repos/yoke
```

**macOS / Linux:**

```bash
chmod +x scripts/setup-copilot.sh scripts/setup-antigravity.sh scripts/setup-vsc.sh
./scripts/setup-copilot.sh
./scripts/setup-antigravity.sh
./scripts/setup-vsc.sh
```

**Windows:**

```powershell
.\scripts\setup-copilot.ps1
.\scripts\setup-antigravity.ps1
.\scripts\setup-vsc.ps1
```

`setup-copilot` ensures `~/.copilot` exists, then symlinks the skills folder, instructions folder, and root copilot instructions file from this repo. Existing files at those paths are backed up.

Verify it:

```bash
# macOS / Linux
ls -la ~/.copilot
ls -la ~/.gemini/config/plugins/yoke

# Windows
Get-ChildItem ~/.copilot
Get-ChildItem ~/.gemini/config/plugins/yoke
```

Then restart VS Code and open a Copilot chat. Your custom instructions should now be in context.

---

## 🌿 Git Worktrees from Specs/Tickets

After running `setup-vsc`, both tasks are available in any workspace:

- **Git: Create Worktree from File** — creates a scoped branch + worktree from the active file.
- **Git: Remove Worktree** — removes a worktree and optionally deletes its branch.

### Creating

1. Open a spec or ticket markdown file.
2. Run `Tasks: Run Task` → `Git: Create Worktree from File`.
3. Select the target repository from sibling Git repos next to the current workspace.
4. Pick a branch prefix (`feature/`, `fix/`, `release/`, `chore/`, `docs/`, or none).
5. Choose a source branch or commit SHA (defaults to `main`).

What happens:

- Creates branch `<prefix><file-basename>` from the source you picked.
- Creates a worktree at `<repo>/.worktrees/<file-basename>`.
- **Optionally** copies `main.code-workspace` to `<file-basename>.code-workspace` if it exists in the target repo.
- **Optionally** copies the relative paths listed in the task definition from the repo root into the worktree. Defaults are `docs/specs` and `docs/tickets`; edit `args` in [`tasks.json`](.vscode/tasks.json) to change them.
- Opens the worktree in a new VS Code window.

### Removing

1. Run `Tasks: Run Task` → `Git: Remove Worktree`.
2. Select the repository that owns the worktree.
3. Pick the worktree to remove.
4. Choose whether to delete the associated branch.

If the worktree has modified or untracked files, the task lists them and asks before forcing removal.

## 📝 Resources

- [Matt Pocock Skills](https://github.com/mattpocock/skills)
- [llama-swap](https://github.com/mostlygeek/llama-swap)