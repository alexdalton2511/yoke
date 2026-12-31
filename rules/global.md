---
trigger: always_on
description: "Global instructions across all workspace services"
---

# Global Instructions

## Behaviour
- Never read, write, or scan `.env*`, `secrets.json`, `appsettings*.json`, or other sensitive files. Provide a copyable snippet or manual instructions instead.
- Respond in ISO 24495-1:2023 plain language.
- Store temporary scripts, sprint specs, and scratch files shared with subagents in `/tmp/<repo>-<slug>/` (never in another conversation's `brain/` folder, and never with sensitive data).
- Do not retry with `BypassSandbox: true` when output already shows a test, analyzer, or build failure; only bypass for actual sandbox blocks (missing path, read-only mount, or network denial).

## Repo Context
- Read `GLOSSARY.md` (or `GLOSSARY-MAP.md` and relevant context glossaries) for each in-scope workspace folder before responding; use canonical terms and flag deviations.
- Read `docs/adr/` when making architectural decisions or when the glossary is insufficient. Treat ADRs as settled unless explicitly told to reopen them.
- Load stack standards before editing or reviewing stack code: [flutter.md](./flutter.md) for Dart/Flutter (`pubspec.yaml`, `*.dart`), [dotnet.md](./dotnet.md) for .NET (`*.sln`, `*.slnx`, `*.csproj`, `*.cs`).
- Offer an ADR only when a decision is **hard to reverse**, **surprising without context**, and **a real trade-off**. Use [ADR-FORMAT.md](../skills/domain-modelling/ADR-FORMAT.md) and `yoke-ctl validate-adr` (or `~/.local/bin/yoke-ctl`).

## Copy, Constants & Commits
- Replace magic numbers and hard-coded user-facing or protocol strings with named constants, enums, resource files, or configuration.
- Use sentence case for all user-facing client and server copy (preserving proper nouns and standard acronyms).
- Use Conventional Commits (`feat`, `fix`, `test`, `refactor`, `docs`, `chore`), subject ≤ 50 chars, body wrapped at 72 chars. Verify with `yoke-ctl validate-commit`.
