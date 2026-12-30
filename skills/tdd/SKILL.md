---
name: tdd
description: Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests.
---

# Test-Driven Development

Red → green loop anchored on public seams. Read `GLOSSARY.md` and relevant `docs/adr/` first so test names match domain language and settled decisions.

## Rules of the Loop
- **Pre-agreed seams only**: Write down the public boundary under test (with one-line notes on what it catches/misses) and confirm it before writing tests. Prefer deep modules with narrow public interfaces.
- **Red before green**: One seam, one failing test, one minimal implementation per vertical slice. Defer refactoring to `review`.
- **Independent oracles**: Assert against known-good literals, worked examples, or specs—never tautologically recompute expected values using production logic. When `formal/` specs or proofs apply, use their theorems and TLC counterexamples as the oracle for failing conformance/trace-replay tests (never use `sorry` as a "red" step).
- **Observable behavior**: Test what callers observe through public APIs, not private methods, call counts, or side-channel DB peeks. Default to one sociable test per behavior at the highest practical seam (HTTP slice or widget/VM + real Store + fake HTTP); reserve solitary unit tests for branch-heavy pure domain/draft invariants and skip pass-through wrappers.

## Boundary Mocking
- Mock **system boundaries only**: external APIs, databases (prefer test DB when sociable), time/randomness, and file system. Do not mock internal collaborators you control (exception: controllable repository or fault-injection stubs are allowed when replaying deterministic TLC edge traces such as concurrency conflicts, partial crashes, or mid-batch expiry).
- Use dependency injection for external dependencies and prefer operation-specific SDK-style methods (one shape per mock, no conditional branching inside mocks) over generic fetchers.
