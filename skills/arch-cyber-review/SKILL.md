---
name: arch-cyber-review
description: "Phase 3 (Architectural + Cyber Review): Harden spec against repo instructions, ADRs, architectural seams, and security principles."
---

# Architectural + Cyber Review

Audit and harden the spec against repository architecture, settled ADRs, and security boundaries before implementation starts.

## Inputs & Context

- Target spec: `docs/specs/<slug>.md`.
- Repo instructions / rules (`rules/*.md`, `AGENTS.md`, `GEMINI.md`, `instructions/*`, `.github/copilot-instructions.md`), `GLOSSARY.md` (or `GLOSSARY-MAP.md`), `docs/adr/`, and session scratch `exploration.md`.
- Read `exploration.md` first; perform surgical code or dependency lookups only where boundary evidence is missing.

## Review Axes

1. **Architecture**:
   - Alignment with repo instructions and settled ADRs.
   - Module depth, boundary/seam clarity, blast radius, and slice independence (no hidden coupling).
   - Failure modes, idempotency, concurrency, backwards compatibility.
2. **Cyber / Security**:
   - AuthN / AuthZ & least privilege.
   - Input validation, boundary sanitization, injection surfaces.
   - Data exposure, PII/secrets handling, logging safety.
   - Dependency / supply-chain / SSRF / path-traversal risks.

## Process

1. Audit spec against both axes.
2. For each gap or risk, propose a concrete spec hardening with options + **Preferred** fix.
3. Apply approved hardenings directly to `docs/specs/<slug>.md`. Record any new architectural tradeoff in `docs/adr/`. In `mode: autonomous`, apply **Preferred** hardenings directly, log assumptions in `sprint-state.md`, and advance (halt only on unresolvable ADR or security blockers).
4. Overwrite affected sections of `exploration.md` in place if security or architectural boundaries changed.
5. Update session scratch `sprint-state.md` (`phase: arch-cyber-review`).

## Exit Gate

When standalone, list hardened items and ask the user to **proceed to `dor-dod`** or **return to `refine` / `discover`**.
