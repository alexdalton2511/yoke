---
name: domain-modelling
description: Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR.
---

# Domain Modeling

Actively sharpen domain language and record settled decisions as they crystallize.

- Challenge conflicts with `GLOSSARY.md` immediately and propose precise canonical terms for fuzzy words.
- Stress-test relationships with edge-case scenarios and cross-reference claims against production code.
- Update `GLOSSARY.md` inline (no implementation details; see [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md)). Create `GLOSSARY.md` and `docs/adr/` lazily.
- Offer an ADR only when a decision is **hard to reverse**, **surprising without context**, and **a real trade-off** (see [ADR-FORMAT.md](./ADR-FORMAT.md)).
- Verify with `python3 tools/yoke_ctl.py validate-glossary <GLOSSARY.md>` and `python3 tools/yoke_ctl.py validate-adr <docs/adr>`.
