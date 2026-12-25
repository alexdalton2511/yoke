---
trigger: glob
globs: "**/*.dart"
description: "Global Flutter & Dart instructions across all workspace apps"
---

# Flutter & Dart Global Coding Standards

## Project Structure & Layer Responsibilities
- **Top-Level Layering + Inner Vertical Slices:** Organize top-level folders by Clean Architecture layer (`domain/`, `data/`, `presentation/`), and organize **within each layer by feature vertical slice** (e.g., `domain/<feature>/`, `data/<feature>/`, `presentation/<feature>/`) to maximize cohesion; keep `common/` minimal for true cross-cutting primitives.
- **`domain/` (Innermost Layer — Pure Dart):** Feature-sliced business models (`freezed` immutable entities/unions) shaped to presentation needs, `Result<T, E>` sealed types, pure domain logic, and **Service Interfaces** (`abstract interface class`) exposing presentation-aligned capabilities. Zero Flutter, MobX, or `http` dependencies.
- **`data/` (Infrastructure Layer):** External adapters—`http` **Typed Clients** (executing HTTP calls and transforming `http.Response` into raw DTOs), `data/` **Services** (implementing `domain/` Service Interfaces, composing one or more Typed Clients, transforming DTOs → Domain models, and catching/translating API failures into client-owned `Result<T, E>` errors), DTOs (`json_serializable`), and explicit mappers. Exposes `get_it` registration extensions.
- **`presentation/` (Host & UI Layer):** Feature-sliced screens, sheets/modals, widgets, **`go_router`** route definitions, **Parent Stores** (depending on `domain/` Service Interfaces), and **ViewModel Stores** (`mobx` / `mobx_codegen`). Wires `domain/` + `data/` at the `get_it` composition root.
- **Dependency Rule:** Strict inward flow (`presentation/` → `domain/` ← `data/`; `domain/` has zero outward dependencies).

## Architecture & Patterns (Terms & Applicability)
- **Hierarchical MobX Store Pattern:**
  - **Parent Stores (`LazySingleton`):** Data-adjacent MobX stores wrapping `domain/` Service Interfaces; own `ObservableFuture` calls and expose them (plus `ObservableList`s for post-fetch mutable lists or shared cross-screen state) to dependent Screen ViewModel Stores.
    - **One `ObservableFuture` Per API Request:** Declare a dedicated `@observable ObservableFuture<Result<T, ApiFailure>>?` field for each distinct service/API operation rather than sharing one future across multiple operations. Name each field `<operationName>Future` to match the operation (e.g., `loadRecipesFuture`, `createRecipeFuture`, `updateRecipeFuture`, `deleteRecipeFuture`).
  - **ViewModel Stores (`Factory`):** Presentation-adjacent MobX stores, **one per presentation context** (each routed screen, modal bottom sheet, fullscreen dialog, or stateful modal flow), each paired with its own **`@freezed` union State Model**; derive state via `@computed` over Parent Store `ObservableFuture`s and/or ViewModel form/workflow state.
    - **When a Sheet/Modal Deserves a ViewModel:** Give a sheet or modal its own ViewModel + `@freezed` state if it (a) reads/reacts to Parent Store observables or dispatches domain actions, (b) owns multi-field/multi-item draft state, validation, dirty-checking, or parsing/conversion rules, or (c) transitions between distinct UI modes/steps.
    - **When to Skip a ViewModel:** Keep trivial stateless pickers (single tap-to-return list), simple yes/no confirmation dialogs, and purely ephemeral widget mechanics (`TextEditingController`, `FocusNode`, `AnimationController`, local expand/collapse) as `StatelessWidget` or `StatefulWidget`. Keep Flutter controllers/keys in `State` and sync values into ViewModel actions so ViewModels stay Flutter-free.
  - **Observable Discipline:** Prohibit `@observable` for anything other than `ObservableFuture`s and `ObservableList`s (lists updated after fetching data), unless state must be shared across multiple screens or components; derive all other state via `@computed`.
  - **Granular `Observer` Placement:** Never wrap an entire `Scaffold`, screen, or sheet in a single `Observer`. Place `Observer`s tightly around the specific subtrees that read observables (e.g., an `AppBar` action indicator, a `SegmentedButton`, and the `Expanded` body), so state updates only rebuild the affected widgets rather than the whole screen or sheet.
  - **Presentation Reactions (`MultiReactionBuilder`):** Place state-driven side-effect reactions (navigation, snackbars, dialogs) on the screen or sheet/modal whose widget lifecycle matches when they should fire. By default, wrap the screen or sheet root in **`MultiReactionBuilder`** returning a list of `ReactionDisposer`s (multi-reaction pattern) for automatic lifecycle-scoped registration and disposal.
- **`ObservableFuture<Result<T, E>>` Extension Pattern:** Encapsulate MobX `FutureStatus` (`pending`/`fulfilled`/`rejected`) + `Result` (`Ok`/`Err`) boilerplate in extension methods/properties on `ObservableFuture<Result<T, E>>` so `@computed` UI states stay declarative.
  - **Prefer Extension Getters:** Use `.isLoading`, `.dataOrNull`, and `.errorOrNull` over raw `FutureStatus` comparisons.
  - **Single Reactive Source for Async State:** Keep auxiliary state supporting an `ObservableFuture` non-observable and update it before the future settles; rely on the `ObservableFuture` status transition as the sole reactive trigger rather than introducing secondary `@observable` fields and post-`await` actions.
  - **Optimistic Cache Mutation with Rollback:** When a Parent Store owns a cache, write optimistic updates directly to the cache before starting the mutation `ObservableFuture` and restore the prior snapshot on `Err` before the future settles—never add parallel pending-state fields.
- **Error Handling & Control Flow:** Model expected domain/API failures with an exhaustive **`sealed class Result<T, E>`** union where `E` is a client-owned sealed error/exception type; reserve thrown exceptions for programmer bugs and unrecoverable faults. Raw API/HTTP failures must never leak past `data/` Services.
- **Domain-Driven Design (DDD) & Client Bounded Context:** Structure `domain/` around app features and **presentation needs** in client **Ubiquitous Language**, never 1:1 mirrors of backend API schemas (even first-party APIs). Define **Service Interfaces** in `domain/` for presentation-shaped capabilities so `data/` Services can adapt or swap external implementations without impacting `presentation/`.
- **Immutable Modeling & Mapping:** Use **`@freezed`** + **`json_serializable`** for strictly immutable domain entities, **Value Objects**, unions, and DTOs—never use `@unfreezed` or disable `makeCollectionsUnmodifiable` (keep collections unmodifiable). Enforce **Explicit Static/Extension Mapping** at the `data/` boundary (no runtime reflection).
- **Networking & Anti-Corruption Layer (ACL):** Apply the **Typed Client Pattern** over `package:http` to transform HTTP responses into raw DTOs. Concrete `data/` **Services** depend on one or more Typed Clients and act as the **ACL**, composing calls, mapping DTOs into client-owned `domain/` models, and translating all HTTP/transport/API errors into client-owned `E` inside `Result<T, E>`.
- **Navigation & Routing:** Use **`go_router`** with declarative, type-safe routes, centralized redirect guards, and deep-link support.
- **Dependency Injection (`get_it`):** Explicit lifetimes—`LazySingleton` for Clients, Services, and Parent Stores; `Factory` for Screen and Sheet/Modal ViewModels (disposed on unmount).

## Dart Language & Code Style
- **Conventions:** Strictly adhere to repository `analysis_options.yaml` (`very_good_analysis` / `flutter_lints`).
- **Final Formatting Pass:** Always run `dart format .` (or `fvm dart format .` in FVM-managed projects) as the final step of any implementation or code change so all modified and generated Dart files match `analysis_options.yaml` formatter settings (`page_width`, `trailing_commas`).
- **Modern Dart Syntax (Dart 3.14+):** Use private named initializing formals (`{required this._field}`) instead of `: _field = field` when assigning constructor parameters to private fields; never suppress `prefer_initializing_formals` with `// ignore:`.
- **Language & Type Safety:** Use Dart 3 **exhaustive `switch` expressions** on `sealed` classes (`Result`, UI states). Prohibit `dynamic` (use `Object?` + pattern matching). Prefer `const` constructors and widgets wherever possible.
- **Composable Private Widgets Over Builder Functions:** Never extract UI subtrees into `_build*` helper methods that return `Widget`. Always extract them into private `StatelessWidget` (or `StatefulWidget`) classes with `const` constructors and explicit parameters so Flutter can preserve element identity, scope rebuilds, and optimize `const` subtrees.
- **No ViewModel Injection Into Child Widgets:** Never pass a Screen or Sheet/Modal ViewModel into child widgets; pass only the state values and explicit callbacks each child needs so child widgets stay decoupled and independently reusable.
- **No Derived State Logic in Widgets:** Keep all state derivation and boolean combinations in ViewModel `@computed` properties rather than computing them inline inside `build` methods; screens and sheets should only read ViewModel properties and pattern-match on their state union.
- **Lifecycle & Disposal:** Always dispose any manual `ReactionDisposer`s (outside `MultiReactionBuilder`), controllers, and `Factory` ViewModels in `State.dispose()` to prevent reaction leaks.
- **Naming & Clarity:** Prohibit single-character variables, vague single-word names, and divider/region comments. Use named parameters for all constructors, methods, and functions.

## Testing Standards
- **Stack & Naming:** `flutter_test`, `mocktail`. Write test descriptions in **Gherkin** format—`Given`, `When`, and `Then` on individual lines via adjacent strings with a trailing space at the end of each preceding line (no `\n` escapes required), using `And` after any step when multiple arrangements, acts, or assertions apply.
- **Grouping & Lifecycle:** Group related tests with `group()` using scoped `setUp()` and `tearDown()` for shared fixture/DI lifecycle (`get_it` reset, mock registration, store disposal).
- **Solitary Testing Discipline:**
  - **Domain & Data Services:** Solitary unit tests mocking `http.Client` or Typed Clients with `mocktail`.
  - **Parent Stores & Screen ViewModels:** Solitary unit tests mocking `domain/` Service Interfaces (for Parent Stores) or Parent Stores (for ViewModels); assert `@computed` states and `ObservableFuture` transitions directly.
  - **Screens (Widget Tests):** Solitary widget tests (`pumpWidget`) injecting a mocked Screen ViewModel via `get_it` + lightweight **Widget Test Helpers** (harness wrapping `MaterialApp`, theme, and router/observer setup) so `Observer` widgets test cleanly in isolation.
- **Style & Execution:** Place all `mocktail` `Mock` classes in a shared `test/mocks/` directory (never inline/duplicate mocks across test files). Inline test-local arrange logic (reserve shared helpers strictly for widget-pump/MobX-harness boilerplate). Eliminate shared mutable state between tests for parallel execution safety.

