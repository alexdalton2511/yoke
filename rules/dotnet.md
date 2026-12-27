---
trigger: glob
globs: "**/*.cs, **/*.csproj, **/*.sln, **/*.slnx"
description: "Global dotnet instructions across all workspace services"
---

# .NET Judgement Standards

Mechanizable layer, immutability, REPR, `TimeProvider`, `#region`, `const` naming (`IDE1006`), async (`CA1849`/`CA2016`), and test-naming rules are enforced by `.editorconfig`, `Directory.Build.props`, and `ArchitectureAndConventionTests`. This file covers only architectural judgement.

## Architecture Applicability
- **Server-Owned Projections & Commands**: Expose view-ready query projections (join aggregates, compute derived/schedule fields, redact unauthorized/surprise fields before serialization). Return updated view projections from mutations, assign IDs/slugs server-side, and emit machine-readable `ProblemDetails` `code` extensions with `401` reserved strictly for auth.
- **Event-Driven / CDC**: Use Change Streams + Resume Tokens for reactive projections, Transactional Outbox for cross-service **Integration Events**, idempotent consumers, and DLQ + bounded retry (backoff + jitter). **Domain Events** = internal facts; **Integration Events** = versioned cross-service contracts.
- **Domain & Boundaries**: Keep **Rich Domain Models** encapsulated (e.g., `entity.Activate()`), repositories thin (no business logic), mappings explicit (no reflection mappers), and external HTTP calls behind **Typed Client** ACLs (`IHttpClientFactory`).
- **Hosting**: Use `HandleAsync` directly in FastEndpoints (no Mediator) and `IOptions<T>` with `ValidateDataAnnotations()` + `ValidateOnStart()`.

## Testing Judgement & Verification
- Default to **Sociable HTTP slice tests** (`WebApplicationFactory` / `IClassFixture<T>` / Testcontainers MongoDB), mocking only external third-party HTTP/clock boundaries. Reserve solitary `Moq` tests for branch-heavy `Core` domain invariants rather than double-testing thin endpoint handlers.
- Arrange domain entities, DTOs, and non-essential scalars with `AutoFixture` (`fixture.Build<T>().With(...).Create()`), pinning only asserted or invariant-required fields. Init shared `Fixture`, `Mock<T>`, and default `sut` in the constructor; inline test-local arrange logic and avoid mutable shared state.
- Use explicit named arguments for boolean parameters and keep `var` inside tests.
- Before finishing, run `dotnet test`, `dotnet format style --severity warn --verify-no-changes`, and `dotnet format analyzers --severity warn --verify-no-changes`.
