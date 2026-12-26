---
trigger: glob
globs: "**/*.cs, **/*.csproj, **/*.sln, **/*.slnx"
description: "Global dotnet instructions across all workspace services"
---

# .NET Judgement Standards

Mechanizable layer, immutability, REPR, `TimeProvider`, `#region`, `const` naming (`IDE1006`), async (`CA1849`/`CA2016`), and test-naming rules are enforced by `.editorconfig`, `Directory.Build.props`, and `ArchitectureAndConventionTests`. This file covers only architectural judgement.

## Architecture Applicability
- **Event-Driven / CDC**: Use **MongoDB Change Streams + Resume Tokens** for reactive projections requiring at-least-once continuity; **Transactional Outbox** when publishing cross-service **Integration Events** to avoid dual writes; **Idempotent Consumers** wherever delivery can replay; **DLQ + bounded retry** (exponential backoff + jitter) so poison events never stall cursors.
- **Events**: **Domain Events** = internal bounded-context facts; **Integration Events** = versioned cross-service contracts.
- **Domain & Boundaries**: Keep **Rich Domain Models** encapsulated (e.g., `entity.Activate()`), repositories thin (no business logic), mappings explicit (no reflection mappers), and external HTTP calls behind **Typed Client** ACLs (`IHttpClientFactory`).
- **Hosting**: Use `HandleAsync` directly in FastEndpoints (no Mediator) and `IOptions<T>` with `ValidateDataAnnotations()` + `ValidateOnStart()`.

## Testing Judgement & Verification
- **Solitary** unit tests (`Moq`) for `Core` domain logic and VSA handlers; **Sociable** integration tests (`WebApplicationFactory` / `IClassFixture<T>` / Testcontainers MongoDB) for HTTP/worker slices, mocking only external third-party HTTP boundaries.
- Arrange domain entities, DTOs, and non-essential scalars with `AutoFixture` (`fixture.Build<T>().With(...).Create()`), pinning only asserted or invariant-required fields. Initialize shared `Fixture`, `Mock<T>`, and default `sut` in the test class constructor; inline test-local arrange logic and avoid mutable shared state.
- Use explicit named arguments for boolean parameters and keep `var` inside tests.
- Before finishing, run `dotnet test`, `dotnet format style --severity warn --verify-no-changes`, and `dotnet format analyzers --severity warn --verify-no-changes`.
