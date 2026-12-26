# ADR Format

ADRs live in `docs/adr/NNNN-slug.md` (created lazily; get the next ID via `python3 tools/yoke_ctl.py next-adr docs/adr`).

```md
# {Short decision title}

{1-3 sentences: context, decision, and why.}
```

Optional sections (only when valuable): `status` frontmatter (`proposed | accepted | deprecated | superseded by ADR-NNNN`), **Considered Options**, **Consequences**.

Offer an ADR only when all three hold: (1) **hard to reverse**, (2) **surprising without context**, (3) **real trade-off** (e.g., architectural shape, lock-in tech, cross-context pattern, deliberate deviation, non-visible constraint, non-obvious rejected alternative). Validate with `python3 tools/yoke_ctl.py validate-adr docs/adr`.
