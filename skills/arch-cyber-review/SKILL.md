---
name: arch-cyber-review
description: "Phase 3 (Architectural + Cyber Review): Harden spec against repo instructions, ADRs, architectural seams, and security principles."
---

# Architectural + Cyber Review

Role: **coordinating primary agent**. Delegate deep code/dependency checks to sub-agents using `files/exploration.md`.

## Inputs & Context

- Target spec: `docs/specs/<slug>.md`.
- Repo instructions / rules (`rules/*.md`, `AGENTS.md`, `GEMINI.md`, `instructions/*`, `.github/copilot-instructions.md`), `GLOSSARY.md`, `docs/adr/`, `files/exploration.md`.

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
3. Apply approved hardenings directly to `docs/specs/<slug>.md`. Record any new architectural tradeoff in `docs/adr/`.
4. Update `files/exploration.md` if security/architectural boundaries changed.
5. Update `files/sprint-state.md` (`phase: arch-cyber-review`).

## Exit Gate

Unless running inside `sprint`, list hardened items and ask user to **proceed to `dor-dod`** or **return to `refine` / `discover`**.
