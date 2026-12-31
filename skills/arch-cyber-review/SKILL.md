---
name: arch-cyber-review
description: "Phase 3 (Architectural + Cyber Review): Harden spec against repo instructions, ADRs, architectural seams, and security principles."
---

# Architectural + Cyber Review

Audit `/tmp/<repo>-<slug>/spec.md` using `exploration.md`, repo rules, `GLOSSARY.md`, and `docs/adr/` (targeted lookups only if boundary evidence is missing).

- **Architecture**: Alignment with rules and ADRs; module depth, seam clarity, thin-client boundary (no client joins, multi-call writes, or 1:1 `ApiClient`→`RemoteService` middle-man layers), blast radius, slice independence; failure modes, idempotency, concurrency, compatibility.
- **Cyber / Security**: AuthN/AuthZ & least privilege; restricted-resource parity (redact server-side on reads, never in UI; guard by-ID writes); input validation, sanitization, injection; PII/secrets/logging safety; dependency, SSRF, and path-traversal risks.
- **Formal Checks (when triggered)**: If the spec hits the formal trigger, require passing `yoke-ctl check-tla` on `formal/tla/*.tla` and review concurrency, retry, crash, and privacy invariants before hardening completes; split open hazards into bugs-to-fix vs accepted trade-offs (record accepted ones in the owning ADR when they meet the ADR bar).

Propose concrete hardenings as options + **Preferred**, apply approved changes to `/tmp/<repo>-<slug>/spec.md` (auto-apply **Preferred** in `mode: autonomous`; halt only on ADR/security blockers), record qualifying ADRs, refresh `exploration.md` if boundaries changed, and checkpoint `sprint-state.md` (`phase: arch-cyber-review`).

**Exit Gate (standalone)**: List hardened items and ask to **proceed to `dor-dod`** or **return to `refine` / `discover`**.
