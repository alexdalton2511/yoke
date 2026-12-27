---
trigger: glob
globs: "**/*.dart"
description: "Global Flutter & Dart instructions across all workspace apps"
---

# Flutter & Dart Judgement Standards

Mechanized structural, MobX (`@action`), routing, and naming checks live in `analysis_options.yaml` and `architecture_and_conventions_test.dart`. This file covers only judgement and workflow heuristics.

## Architecture & MobX Judgement
- **Client Bounded Context**: Shape `domain/` models and Service Interfaces around presentation needs in client Ubiquitous Language, never 1:1 mirrors of backend schemas. Attach pure domain logic/projections to entities (`const Entity._()`) or typed `extension`s rather than helper files in `presentation/`.
- **ACL & Errors**: `data/` **Typed Clients** map HTTP responses to DTOs; `data/` **Services** compose clients, map DTOs to domain models, and translate every transport/API failure into client-owned `Result<T, E>` (no raw HTTP errors past `data/`).
- **ViewModel Scope**: Give a sheet/modal its own `Factory` ViewModel + `@freezed` state if it reads/dispatches Parent Store actions, owns multi-field draft/validation/dirty-check/conversion state, or switches UI modes. Keep trivial tap-to-return pickers, yes/no dialogs, and ephemeral widget mechanics (`TextEditingController`, `FocusNode`, `AnimationController`, expand/collapse) in widget `State`, syncing values into ViewModel actions.
- **`@observable` Discipline**: On **Parent Stores** and projection-only ViewModels, restrict `@observable` to `ObservableFuture`s (one `<operationName>Future` per API op) and `ObservableList`s (plus intentional cross-screen shared state). On form/workflow **draft ViewModels**, private draft `@observable` fields are allowed so `@computed` can derive immutable state; derive all other state via `@computed`.
- **Single Reactive Async Trigger**: Keep auxiliary state supporting an `ObservableFuture` non-observable and update it before the future settles. For optimistic cache mutations, mutate the cache before starting the future and restore the snapshot on `Err` before settling.
- **Reactions & Disposal**: Wrap screen/sheet roots in `MultiReactionBuilder` for lifecycle-scoped side effects (navigation, snackbars, dialogs, screen-lifecycle ViewModel resets). Prefer call-site per-item `Observer`s passing plain values/enums over `ValueGetter` closures. Dispose manual `ReactionDisposer`s, controllers, and `Factory` ViewModels in `State.dispose()`.
- **Standalone `package:material_ui` Routing**: Verify iOS edge-swipe pop behavior at the router test seam when adding shell or pushed routes.

## Testing & Formatting
- Mock `http.Client` / Typed Clients for `data/` services, domain Service Interfaces for Parent Stores, Parent Stores for ViewModels, and ViewModels (via `get_it` + widget harness) for widget tests. Inline test-local arrange logic and avoid shared mutable state.
- Focus solitary unit tests on behavioral edges (services, stores, ViewModels, projections); skip isolated tests for trivial getters, enum maps, or pass-through helpers already exercised through those seams.
- Run `dart format .` (or `fvm dart format .`), `flutter analyze`, and `flutter test` as the final verification step.
