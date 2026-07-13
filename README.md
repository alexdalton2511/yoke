# Yoke

Yoke is a standing multi-repo planning environment that spawns scoped multi-repo implementation environments on demand.

It also houses shared AI agent configuration — skills, instructions, and agents loaded automatically by GitHub Copilot via a symlink to `~/.copilot`.

## Contents

- `copilot-instructions.md` — Global coding standards and behaviour rules loaded into every Copilot session
- `instructions/` — Technology-specific coding standards and behaviour rules loaded into Copilot sessions on-demand
- `skills/` — Custom skill definitions extending Copilot for project-specific workflows
- `agents/` — Custom agent definitions
- `scripts/` — Setup scripts for macOS and Windows

## Common Coding Standards

This repo is the single source of truth for coding standards. Standards defined here apply across all repositories unless a repo's `CLAUDE.md` explicitly overrides them.

| File                                   | Scope         | Purpose                                                                                                         |
| -------------------------------------- | ------------- | --------------------------------------------------------------------------------------------------------------- |
| `copilot-instructions.md`              | All repos     | Global behaviour rules, response style, and repo-context loading instructions loaded into every Copilot session |
| `/instructions/dotnet.instructions.md` | C#/.NET repos | Architecture patterns, language version, naming conventions, testing standards                                  |

Individual repos should **not** duplicate these standards in their `copilot-instructions.md`; they should only add project-specific overrides or additions.

**Rule:** if a standard belongs to all projects of a given technology, it lives here. If it's specific to one repo, it lives in that repo's `copilot-instructions.md`.

When creating a `copilot-instructions.md` for a new repo, use the [`init-copilot-instructions`](./skills/init-copilot-instructions/SKILL.md) skill — it is aware of the common standards in this repo and will produce only the project-specific additions, avoiding duplication.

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

| File                      | Location  | Purpose                                                                  |
| ------------------------- | --------- | ------------------------------------------------------------------------ |
| `copilot-instructions.md` | .github/  | Project-specific instructions (auto-loaded by Copilot)                   |
| `CONTEXT.md`              | Repo root | Domain glossary — canonical terms and language                           |
| `CONTEXT-MAP.md`          | Repo root | Multi-context repos only — maps bounded contexts and their relationships |
| `docs/adr/`               | Repo      | Architectural Decision Records                                           |

`copilot-instructions.md` is auto-loaded when the repo is in your workspace. `CONTEXT.md` and ADRs are read on-demand per the instructions in `copilot-instructions.md`.

## Contributing

**All changes go through the repo — no local edits to `~/.copilot`.**

1. Create a branch: `git checkout -b feature/my-change`
2. Make your changes (new skills, agent definitions, instruction updates)
3. Open a pull request with a description of what and why
4. Get a review before merging

### Experimenting

Want to try a new skill or tweak instructions? Same process — branch, experiment, PR when ready. The symlink means your local `~/.copilot` always reflects your current branch.

## Running local models

The Yoke workspace contains a `docker-compose.yml` file that can be used to run local models for testing and development purposes. The [llama-swap](https://github.com/mostlygeek/llama-swap) project is used to run the models in a Docker container and hot-swap the models in memory when selected from VSCode Copilot Chat.

## Configuring the models

`llama-swap` uses `./config.yaml` to configure the models to be loaded. `./config.yaml` is mounted as a volume via `./docker-compose.yml` so you can edit the file and restart the container to load new models.

## Warming the model cache

Install the [HuggingFace CLI](https://huggingface.co/docs/huggingface_hub/en/guides/cli).

**Recommended**: Create a HuggingFace account and authenticate to avoid rate limits and limited download speeds.
```bash
hf auth login
```

Run the following command, targeting your desired model, to warm the cache.

```bash
hf download unsloth/Qwen3.6-35B-A3B-GGUF --include "*Q4_K_M*"
```

## Running the container

To run the local models, use the following command:

```bash
docker-compose up -d
```

This will start the `llama-swap` container and make the models available for testing and development.

## Adding the models to VSCode Copilot Chat

Open the Language Models JSON (`CMD` + `Shift` + `P` → "Chat: Open Language Models (JSON)") and add the following configuration:

```json
[
    {
        "name": "Local",
        "vendor": "customendpoint",
        "apiType": "chat-completions",
        "models": [
            {
                "id": "qwen3.6",
                "name": "Qwen3.6 35B A3B",
                "url": "http://localhost:8080/v1/chat/completions",
                "toolCalling": true,
                "vision": false,
                "maxInputTokens": 115000,
                "maxOutputTokens": 16000
            }
        ]
    }
]
```