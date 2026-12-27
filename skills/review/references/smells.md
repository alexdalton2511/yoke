# Fowler Code Smells Baseline

Judgement-call heuristics (*Refactoring*, ch. 3) for the **Standards & Smells** axis. Repository rules always override; skip linter/compiler/formatter items. Label each finding as a heuristic (e.g., `possible Feature Envy`).

- **Mysterious Name**: Unclear intent → rename or clarify design.
- **Duplicated Code**: Repeated logic shape → extract and reuse.
- **Feature Envy**: Reaches into another object's data → move onto data owner (or server projection).
- **Data Clumps**: Fields travel together → bundle into a Value Object.
- **Primitive Obsession**: Raw primitive stands for invariant concept → introduce domain type.
- **Repeated Switches**: Same discriminant switch recurs → consolidate into polymorphism/map.
- **Shotgun Surgery**: One change scatters across modules → colocate or collapse layers.
- **Divergent Change**: One module changes for unrelated reasons → split by responsibility.
- **Speculative Generality**: Unused future hooks → delete/inline.
- **Message Chains**: Deep `a.b().c().d()` → expose capability at boundary.
- **Middle Man**: Pure pass-through wrapper (`Client`→`Service`→`Port` or `ApiClient`→`RemoteService`) → call target directly.
- **Refused Bequest**: Subtype stubs inherited behavior → favor composition or narrower interface.
