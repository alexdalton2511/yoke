# ⚓ Yoke

**A personal steering repo for VS Code + GitHub Copilot setup.**

Yoke is where my Copilot skills, Copilot instructions, Antigravity plugin configuration, and local-LLM glue code live. It is not a product, a framework, or a team standard. It is one person's toolkit, made public in case any piece of it is useful to borrow.

The name is a reference to the multi-repo workspace harness it sits on top of: a standing planning environment that spawns scoped implementation environments on demand.

---

## 🚀 What It Actually Contains

- **Copilot configuration** — `copilot-instructions.md` and the [`instructions/`](./instructions) and [`skills/`](./skills) folders that GitHub Copilot loads via symlinks inside `~/.copilot`.
- **Antigravity plugin configuration** — [`plugin.json`](./plugin.json), [`rules/`](./rules) (using Antigravity `trigger` / `globs` frontmatter to mirror `instructions/`), and [`skills/`](./skills) symlinked into `~/.gemini/config/plugins/yoke`.
- **Setup helpers** — symlink setup scripts under [`scripts/`](./scripts).
- **Local model hosting** — a [`docker-compose.yml`](./docker-compose.yml) running [llama-swap](https://github.com/mostlygeek/llama-swap) plus a [`config.yaml`](./config.yaml) for model selection.
- **Room for more services** — today it is mostly LLMs; tomorrow it might be Portainer, or whatever else I am debugging.

---

## ⚙️ Getting It Working

There are two setup scripts. Run the ones you need:

| Script                                                                                                | What It Does                                                                                                   | Heads Up                                                                 |
| ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| [`setup-copilot.sh`](./scripts/setup-copilot.sh) / [`setup-copilot.ps1`](./scripts/setup-copilot.ps1) | Symlinks `~/.copilot/skills`, `~/.copilot/instructions`, and `~/.copilot/copilot-instructions.md` to this repo | Backs up any existing files with those names. Read the script first.     |
| [`setup-antigravity.sh`](./scripts/setup-antigravity.sh) / [`setup-antigravity.ps1`](./scripts/setup-antigravity.ps1) | Symlinks `plugin.json`, `skills`, and `rules` into `~/.gemini/config/plugins/yoke`                             | Backs up any existing files with those names. Read the script first.     |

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
chmod +x scripts/setup-copilot.sh scripts/setup-antigravity.sh
./scripts/setup-copilot.sh
./scripts/setup-antigravity.sh
```

**Windows:**

```powershell
.\scripts\setup-copilot.ps1
.\scripts\setup-antigravity.ps1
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

## 📝 Resources

- [Matt Pocock Skills](https://github.com/mattpocock/skills)
- [llama-swap](https://github.com/mostlygeek/llama-swap)