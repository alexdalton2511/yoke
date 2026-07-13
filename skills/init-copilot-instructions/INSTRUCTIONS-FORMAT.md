# copilot-instructions.md Format

`copilot-instructions.md` is a project-specific context file placed at the repo root. It is auto-loaded by GitHub Copilot for every conversation in that workspace.

## Purpose

`copilot-instructions.md` contains only what is **specific to this repository** — overrides and additions beyond what the common files already define. It is not a coding standards document. It is not a copy of any instructions file.

Before writing any section, ask: *"Is this already covered by `copilot-instructions.md`, or any other `*.instructions.md` file? If yes, omit it.*

## Canonical Sections

### Project Description *(always include)*

One or two sentences: what this service/app does and why it exists. Name the bounded context it belongs to.

```md
# <Service Name>

<1-2 sentence description of what this service does and its role in the platform.>
```

### Technology Overrides *(only if deviating from defaults)*

List only what differs from the common files. Do not repeat defaults.

```md
## Technology

- .NET 9.0
```

If the project uses the default (.NET 8.0, MobX, etc.), omit this section entirely.

### Architecture *(only if deviating from standard)*

Describe what differs from Clean Architecture + DDD + CQRS + MediatR + FluentValidation. If the project follows standard architecture exactly, omit this section.

```md
## Architecture

<Describe the architecture and how it differs from the standard. Include layer boundaries if non-standard.>
```

### Project-Specific Conventions *(only if additional rules exist)*

Rules specific to this repo not covered by `dotnet.instructions.md` or `flutter.instructions.md`. Do not repeat standards already defined in those files.

```md
## Conventions

- <Project-specific rule>
- <Project-specific rule>
```

### Local Development *(include if non-trivial)*

Commands to start the service locally. Skip if a `README.md` already covers this adequately and is kept up to date.

```md
## Local Development

<Command to start local environment, e.g. docker compose command>

Local ports:
- <Service>: <port>
```

### Sensitive Areas *(only if applicable)*

A table of paths or areas where mistakes have outsized impact. Be specific about the risk.

```md
## Sensitive Areas

| Area               | Risk                                                   |
| ------------------ | ------------------------------------------------------ |
| `src/path/to/area` | <Why this is dangerous — financial, legal, auth, etc.> |
```

### Constraints *(only if applicable)*

Explicit restrictions on what Claude must not do without explicit permission in this repo. Only list constraints that go beyond the global rule ("never add packages without proposing first").

```md
## Constraints

- <Constraint specific to this repo>
```

## Rules

- **No behaviour or tone rules** — those live in `copilot-instructions.md`
- **No tech stack declarations** — those live in `copilot-instructions.md`
- **No coding standards that match the defaults** — those live in `*.instructions.md` files
- **No testing framework declarations** unless overriding the default (xUnit + Moq + AutoFixture / flutter_test + mocktail)
- **Omit any section that would be empty** — a lean `copilot-instructions.md` is a good `copilot-instructions.md`
