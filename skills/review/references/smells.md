# Fowler Code Smells Baseline

Apply this fixed set of Fowler code smells (*Refactoring*, ch. 3) during the **Standards & Smells** review axis, even when a repository has minimal documented standards.

## Binding Rules

1. **Repository standards override.** A documented repository rule or instruction always wins. Where repository standards endorse a pattern this baseline would flag, suppress the smell.
2. **Always a judgement call.** Report each smell as a labelled heuristic (for example, `possible Feature Envy`), never as a hard standard breach. Skip anything already enforced by formatters, linters, or compilers.

## Smells (`what it is` → `how to fix`)

- **Mysterious Name**: Function, variable, or type name hides what it does or holds. → Rename to reveal intent; if no clear name fits, clarify the design.
- **Duplicated Code**: Same logic shape recurs across hunks or files in the diff. → Extract the shared shape and call it from both sites.
- **Feature Envy**: Method reaches into another object's data more than its own. → Move the method onto the type that owns the data.
- **Data Clumps**: Same group of fields or parameters repeatedly travels together. → Bundle them into a dedicated type or Value Object.
- **Primitive Obsession**: Raw primitive or string stands in for a domain concept with invariants. → Introduce a small domain type or Value Object.
- **Repeated Switches**: Same `switch` or `if`-cascade over the same discriminant recurs across sites. → Consolidate into exhaustive polymorphism or a single shared dispatch map.
- **Shotgun Surgery**: One logical change requires scattered edits across many unrelated files. → Colocate responsibilities that change together into one module.
- **Divergent Change**: One module or class is modified for multiple unrelated reasons. → Split so each module has one reason to change.
- **Speculative Generality**: Hooks, parameters, or abstractions added for unrequested future cases. → Delete unused indirection; inline until needed.
- **Message Chains**: Deep `a.b().c().d()` traversal couples caller to intermediate structure. → Expose the capability directly at the boundary object.
- **Middle Man**: Type or function mostly forwards calls without adding domain value or boundary translation. → Remove the wrapper and call the target interface directly.
- **Refused Bequest**: Subtype or implementation ignores or stubs out inherited contract behavior. → Replace inheritance with composition or narrow the interface.
