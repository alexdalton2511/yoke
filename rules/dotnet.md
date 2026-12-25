---
trigger: glob
globs: "**/*.cs, **/*.csproj, **/*.sln"
description: "Global dotnet instructions across all workspace services"
---

# .NET Backend API & Global Coding Standards

## Project Structure & Layer Responsibilities
- **`Core` (Domain & Ports):** Persistence-ignorant Rich Domain Models, Aggregates, Value Objects, pure domain services, and port interfaces (`IRepository`, external client abstractions). Keep BSON/MongoDB conventions and class maps in `Integrations`. Zero outward dependencies.
- **`Integrations` (Adapters):** External implementations—MongoDB repositories, Typed HTTP Clients (**Anti-Corruption Layer**), messaging/outbox adapters. Exposes composition-root extensions (e.g., `AddInfrastructureServices`).
- **`WebAPI` (Host / VSA):** **Vertical Slice Architecture (VSA)** using **FastEndpoints** (**REPR** pattern: Request, Endpoint, Response, FluentValidation `Validator`). Use-case orchestration lives directly in `HandleAsync` (no Mediator).
- **`Worker` (Background Host):** `BackgroundService` hosts for reactive out-of-band processing (**Change Stream Workers**, **Outbox Relays**, scheduled jobs).
- **Dependency Rule:** Strict inward flow (`WebAPI` / `Worker` → `Integrations` → `Core`).

## Architecture & Patterns (Terms & Applicability)
- **Event-Driven Microservices & CDC:**
  - **MongoDB Change Streams + Resume Tokens:** Persistent cursor checkpointing; use for reactive out-of-band sync/projections requiring at-least-once continuity across worker restarts.
  - **Transactional Outbox:** Atomic write of domain state + outbox record in a single MongoDB transaction, tailed by `Worker`; use when publishing **Integration Events** across service boundaries to prevent dual-write inconsistency and decouple external contracts from internal schemas.
  - **Idempotent Consumer:** Deduplication key or conditional upsert; required wherever **At-Least-Once Delivery** (Change Streams, brokers) can replay events.
  - **Dead-Letter Queue (DLQ) & Bounded Retry:** Exponential backoff + jitter for transient faults, then park poison events in DLQ so the stream cursor never stalls indefinitely.
  - **Domain Events vs. Integration Events:** Domain Events = internal bounded-context facts; Integration Events = versioned, stable cross-service contracts.
- **Domain-Driven Design (DDD):** **Rich Domain Models** using **Aggregates/Aggregate Roots**, immutable **Value Objects**, and encapsulated state mutations (e.g., `user.Activate()`). Enforce **Explicit Static Mapping / Extension Projections** for DTO ↔ Domain translations (no reflection mappers like AutoMapper).
- **Persistence:** **Thin CRUD Repositories** implementing `Core` port interfaces; strictly exclude business logic.
- **Error Handling & Control Flow:** **Centralized Exception Handling Middleware** translating domain/application exceptions into **RFC 9457 Problem Details**; avoid per-endpoint try/catch boilerplate.
- **External Integrations & Config:** **Typed Client Pattern** (`IHttpClientFactory`) as an **Anti-Corruption Layer (ACL)**. **Options Pattern** (`IOptions<T>`) with `ValidateDataAnnotations()` and `ValidateOnStart()` for fail-fast startup validation.
- **Dependency Injection:** Constructor injection with explicit lifetimes (`Scoped` default, `Singleton` for stateless/thread-safe infrastructure).

## C# Language & Code Style (.NET 11)
- **Conventions:** Strictly adhere to repository `.editorconfig` rules.
- **Style & Analyzer Verification:** Use **PascalCase** for all `const` fields and `const` locals (per `.editorconfig` `constants_pascal`). Before reporting completion on any `.NET` change, run `dotnet format style --severity warn --verify-no-changes` and `dotnet format analyzers --severity warn --verify-no-changes` (and check IDE `problems`) alongside `dotnet test`, because `dotnet build` does not enforce IDE-only naming rules (`IDE1006`) even when `EnforceCodeStyleInBuild` is `true`.
- **Language & Immutability:** Use **pattern matching** (`is` / `is not`) for null, constant, and type checks. Use **`record`** with `{ init; }` and `required` for immutable DTOs and Value Objects. Use **`TimeProvider`** for temporal abstraction. Use `System.Text.Json`.
- **Async Discipline:** Propagate `CancellationToken` end-to-end across all I/O boundaries; prohibit sync-over-async (`.Result`, `.Wait()`).
- **Naming & Clarity:** Prohibit single-character variables, vague single-word names, and `#regions`. Use explicit named arguments for boolean parameters.

## Testing Standards
- **Stack & Naming:** xUnit, Moq, FluentAssertions, AutoFixture. Naming: `UnitOfWork_StateUnderTest_ExpectedBehavior`.
- **Test Strategy (Solitary vs. Sociable):**
  - **Solitary Unit Tests:** Test `Core` domain logic and VSA handlers in isolation; mock `Core` port interfaces (`IRepository`, ACL clients) with Moq.
  - **Sociable Integration Tests:** Test `WebAPI` / `Worker` slices against real MongoDB via **Testcontainers** (`WebApplicationFactory` / `IClassFixture<T>`); mock only external third-party HTTP/ACL boundaries.
- **Style & Execution:** Inline test-local arrange logic (no test helper methods or `#regions`; container/host lifecycle belongs in `IClassFixture<T>`). Prefer `var` in tests. Chain AutoFixture/Moq setups fluently per line. Eliminate shared mutable process state for parallel test safety.
- **AutoFixture Arrangement:** Always arrange domain entities, DTOs, and non-essential scalar inputs with `AutoFixture` (`fixture.Build<T>().With(...).Create()` / `fixture.Create<T>()`) instead of hand-rolled object literals; pin only properties directly asserted or required by test logic. Register custom value generators (e.g., `DateOnly`) on `Fixture` when needed.
- **Test Constructor Setup:** Use the test class constructor to initialize common per-test arrangement (`Fixture`, shared `Mock<T>` dependencies, and default `sut`) since xUnit creates a fresh instance per test, keeping each test focused on its specific overrides and assertions.
