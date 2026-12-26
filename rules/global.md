---
trigger: always_on
description: "Global instructions across all workspace services"
---

# Global Instructions

## Behaviour

- Never read or write to `.env`, `secrets.json`, `appsettings.json` or any other files you deem sensitive, the user must make these changes manually. Instead, provide a copyable snippet or instructions for the user to apply the changes themselves.
- Respond in ISO 24495-1:2023 plain language

## Repo Context

Before responding to any task, identify which workspace folder(s) are in scope and read `GLOSSARY.md` from each of those folders if it exists. This file contains the canonical domain language — use its terms precisely and flag any deviation.

If a `GLOSSARY-MAP.md` exists at the repo root instead of (or alongside) `GLOSSARY.md`, the repo has multiple bounded contexts. Read the map to discover which contexts exist, where their individual `GLOSSARY.md` files live, and how they relate to each other. Then read the specific glossary file(s) relevant to the current task.

When making an architectural decision, or when `GLOSSARY.md` is insufficient to answer a question, read the `docs/adr/` directory in the relevant workspace folder. Treat recorded ADRs as settled decisions — do not re-open or contradict them without explicit instruction.

Before reading, editing, or reviewing stack-specific code, load the matching language standards directly if they are not already in context: read [flutter.md](./flutter.md) when working with Dart/Flutter (`pubspec.yaml` or `*.dart`), and read [dotnet.md](./dotnet.md) when working with .NET (`*.sln`, `*.slnx`, `*.csproj`, or `*.cs`).

Only offer to create an ADR when all three are true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the format in [ADR-FORMAT.md](../skills/domain-modelling/ADR-FORMAT.md).

## Code Style

- Avoid magic numbers. Use named constants, static readonly fields, or enums instead.
- Parameterize all hard-coded strings. Use constants, static readonly fields, enums, resource files, or configuration.
- Use sentence case for all user-facing client and server copy (preserving proper nouns and standard acronyms).

## Commits
- Use Conventional Commits: `<type>: <description>`
- Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`
- Keep subject ≤ 50 chars, body wrapped at 72 chars
