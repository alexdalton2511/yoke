---
name: init-copilot-instructions
description: Generate a lean copilot-instructions.md for a new repository by interviewing the developer. Produces only project-specific overrides and additions — never duplicates common standards. Use when initialising a new repo or when a repo is missing a copilot-instructions.md.
disable-model-invocation: true
---

## What to do

Interview the developer to gather the information needed to generate a `.github/copilot-instructions.md` for the target repository. Ask questions one at a time. Generate the file only after all answers are collected.

## Before you start

Read the following files from this directory to understand what must NOT appear in the generated `copilot-instructions.md`:

- `../copilot-instructions.md` — global behaviour, context, tech constraints
- `../instructions/**` - technology-specific coding standards and behaviour rules loaded into Copilot sessions on-demand

Also read `INSTRUCTIONS-FORMAT.md` (adjacent to this file) for the canonical sections, rules, and format.

## Interview

Ask these questions one at a time. Wait for each answer before continuing.

1. **What is this project?** Service or app name and a 1–2 sentence description of what it does and its role in the platform.

2. **What language and technology?** (.NET / Flutter / other — if other, describe)

3. *(If .NET)* **Does this repo use a different .NET version than the default (8.0)?** If yes, which version?

4. **Does it follow standard architecture?** For .NET: Clean Architecture + DDD + CQRS via MediatR + FluentValidation. For Flutter: MobX stores + view models. If it deviates, describe what differs.

5. **How do you run this service locally?** Provide the command(s), and list any notable local ports. Skip if there is nothing beyond `dotnet run` or `flutter run`.

6. **Are there any sensitive areas that require extra care?** (e.g. financial calculations, auth, legal/compliance obligations) If yes, name the path and describe the risk.

7. **Are there any repo-specific constraints?** Things Copilot must not do without explicit permission in this repo — beyond the global rule that package dependencies always require a proposal first.

8. **Are there any project-specific conventions** not covered by the standards in `dotnet.instructions.md` or `flutter.instructions.md`?

## Generation rules

- Only write a section if the interview answer justifies it. Omit empty sections.
- Before writing any rule or constraint, check: is it already in `copilot-instructions.md`, `dotnet.instructions.md`, or `flutter.instructions.md`? If yes, discard it — do not write it.
- Follow the format defined in `INSTRUCTIONS-FORMAT.md`.
- The generated file must be lean. A `copilot-instructions.md` with three sections is better than one with eight that duplicate common files.

## When NOT to use this skill

- To update an existing `copilot-instructions.md` — edit it directly
- To populate `CONTEXT.md` — use the `grill-with-docs` skill
- To create ADRs — use the `grill-with-docs` skill
