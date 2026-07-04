# AI Harness

A centralized, modular control plane for AI context, custom developer skills, and autonomous agents. This repository acts as the single source of truth for steering LLMs and AI coding assistants, ensuring consistent, high-context interactions while keeping token usage efficient.

---

## 🏛️ Architecture

The harness relies on a **lazy-loaded context paradigm**. Instead of cramming every architectural rule into a massive, single prompt, a lightweight base profile dynamically pulls in technology-specific deep dives, skills, and agent instructions as needed.

### Directory Structure

```text
├── copilot-instructions.md  # Global rules, personality, and behavioral guardrails
├── tech/                    # Technology-specific context stacks (lazily loaded)
│   ├── DOTNET.md
│   ├── FLUTTER.md
│   └── MONOGAME.md
├── skills/                  # Reusable task-specific prompts, scripts, or tools
│   └── grill-with-docs.md
└── agents/                  # Specialized agent configurations and workflows
    └── orchestrator.md
└── scripts/                 # Reusable scripts and automation tools
    └── setup.sh

## ⚙️ Setup
