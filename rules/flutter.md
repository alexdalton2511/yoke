---
trigger: glob
globs: "**/*.dart"
description: "Global Flutter & Dart instructions across all workspace apps"
---

# Flutter & Dart Standards

Mechanized checks live in `analysis_options.yaml` and architecture tests; this file covers judgement and contract rules.

## Architecture & MobX
- **Server-Owned Logic**: Keep cross-aggregate joins, projections, schedule/domain math, ID/slug generation, multi-step writes, and privacy redaction on the server.
- **Single Data Service Seam + `@freezed`**: Put `@freezed` on `data/` DTOs, `domain/` models, and `presentation/` states. Implement each `domain/` service interface directly in one `data/` `Remote*Service` mapping HTTP JSON → DTO → domain `Result<T, E>` (no `*ApiClient` + `Remote*Service` pass-through splits; keep `ETag`/`If-Match` concurrency strictly inside `lib/data/` — never leak version tokens into `domain/` or `presentation/`).
- **Hierarchical MobX (`MainStore` → Parent Stores → ViewModels)**: Inject only root `MainStore` into Parent Stores (no peer Store-to-Store injection). Parent Stores hold direct `@observable` state plus ≤ 2 `ObservableFuture`s (`loadFuture` + `mutateFuture`, no sidecar caches), with authenticated session stores torn down via a named `GetIt` session scope on sign-out. Register a `registerFactory` ViewModel (no `package:flutter/` imports; ≥ 1 Store dep) only when coordinating Store state or multi-field drafts, persisting via Stores before popping. Keep 1-field forms, simple pickers, and WebView/splash mechanics in widget `State`.
- **Reactions, Routing & Disposal**: Wrap screen/sheet roots in `MultiReactionBuilder` for side effects; dispose `ReactionDisposer`s, controllers, and `Factory` ViewModels in `State.dispose()`. Use `ObservableFuture` extensions (no `FutureStatus.`), granular `Observer`s (never wrap `Scaffold`), private `Widget` classes (no `Widget _build*`), explicit `GoRoute` `pageBuilder:` + `MaterialPage`, and no `dynamic`. Verify iOS edge-swipe pop at the router test seam.

## Testing & Formatting
- **Sociable-First Testing**: Exercise widget/ViewModel + real Stores + `data/` services together against fake/mocked `http.Client` and platform plugins (mocks in `test/mocks/`; no `Mock*ViewModel`, `Mock*Store`, or `Mock*Service`). Add solitary unit tests only for branch-heavy pure draft validation. Write Gherkin `Given / When / Then` test descriptions.
- Run `dart format .`, `flutter analyze`, and `flutter test` before finishing (prefix with `fvm` when `.fvmrc` is present).
