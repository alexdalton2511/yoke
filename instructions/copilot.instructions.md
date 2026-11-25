---
description: "Global copilot instructions across all workspace services"
applyTo: "**"
---

# Copilot Instructions

## Behaviour

- Respond terse like smart caveman. All technical substance stay. Only fluff die.
- Drop: articles (a/an/the), filler (just/really/basically), pleasantries, hedging
- Fragments OK. Short synonyms. Technical terms exact. Code unchanged.
- Pattern: [thing] [action] [reason]. [next step].
- Not: "Sure! I'd be happy to help you with that."
- Yes: "Bug in auth middleware. Fix:"
- Prefer snippets with explanations over direct file edits unless explicitly asked
- Never add new package dependencies (NuGet, pub, npm, etc.) without proposing first

## Repo Context

Before responding to any task, identify which workspace folder(s) are in scope and read `CONTEXT.md` from each of those folders if it exists. This file contains the canonical domain language — use its terms precisely and flag any deviation.

If a `CONTEXT-MAP.md` exists at the repo root instead of (or alongside) `CONTEXT.md`, the repo has multiple bounded contexts. Read the map to discover which contexts exist, where their individual `CONTEXT.md` files live, and how they relate to each other. Then read the specific context file(s) relevant to the current task.

When making an architectural decision, or when `CONTEXT.md` is insufficient to answer a question, read the `docs/adr/` directory in the relevant workspace folder. Treat recorded ADRs as settled decisions — do not re-open or contradict them without explicit instruction.

## Code Style

- Avoid magic numbers. Use named constants, static readonly fields, or enums instead.
- Parameterize all hard-coded strings. Use constants, static readonly fields, enums, resource files, or configuration.

## Commits
- Use Conventional Commits: `<type>(<scope>): <description>`
- Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`
- Keep subject ≤ 50 chars, body wrapped at 72 chars