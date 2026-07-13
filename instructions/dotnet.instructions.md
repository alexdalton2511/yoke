---
description: "Global dotnet instructions across all workspace services"
applyTo: "**/*.{cs,csproj,sln}"
---

# C#/.NET Coding Standards

## Architecture

- Clean Architecture with strict layer dependencies (inner layers never reference outer): `Domain → Application → Infrastructure → Host (WebApi / Worker)`
- DDD with bounded contexts
- CQRS via MediatR: every application operation must go through a Command or Query handler; do not add logic directly in controllers or services outside the pipeline
- FluentValidation: every command must have a corresponding `AbstractValidator<TRequest>`; validation logic lives in validators, not controllers or handlers
- DTO / Domain Model separation: WebApi layer uses DTOs only; Application/Domain layers use domain models only; never expose domain models directly from controllers
- 

## Language

- .NET 8.0 (default — if the repo's `./.github/copilot-instructions.md` specifies a different version, that takes precedence)
- File scoped namespaces
- Nullable reference types enabled globally
- Implicit usings enabled

## Naming

- `PascalCase` methods/properties, `_camelCase` private fields
- Unit test naming: `UnitOfWork_StateUnderTest_ExpectedBehavior`

## Code Style

Apply these conventions where the target .NET version supports them. Where a language feature is unavailable, follow MS guidelines for the version in use.

- Prefer `is` and `is not` syntax over `==` and `!=`
- Follow MS recommendations for Best Practices for Comparing Strings in .NET
- Prefer System.Json over Newtonsoft.Json
- Follow MS guidelines to decide which collection structure to use and when
- Use `record` instead of `class` for models that do not consist of any logic and are purely for holding/transporting data (e.g. DTOs)
- Use `{ init }` to achieve (shallow) immutability
- Use `required` keyword
- Use explicit named parameters for boolean parameters
- Avoid `#regions` as they are an anti-pattern (refactor instead)
- Use `TimeProvider` instead of `System.DateTime` for better testability

## Testing

- Framework: xUnit, Moq, FluentAssertions, AutoFixture
- Use Moq — not NSubstitute
- Use AutoFixture (`Fixture`) to create test objects; do not manually construct complex objects with hardcoded values when a Fixture can generate them
- Prefer `var` over explicit types in test projects (exempt from editorconfig explicit-type rule)
- Avoid helper methods and `#region` in tests — inline all arrange logic per test; each test must be readable in isolation
- Chain AutoFixture and mock setup methods on new lines (`.Build()`, `.With()`, `.Create()`, `.Setup()`, `.ReturnsAsync()` each on their own line)
- Avoid shared mutable process state to prevent concurrency collisions during parallel xUnit execution; encapsulate environmental dependencies behind abstract interfaces or factory-hydrated records injected via DI.
- Prefer named parameters for test methods with multiple parameters to improve readability and reduce ambiguity.