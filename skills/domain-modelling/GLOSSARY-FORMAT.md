# GLOSSARY.md Format

Single context: root `GLOSSARY.md`. Multi-context: root `GLOSSARY-MAP.md` pointing to each context's `GLOSSARY.md`.

```md
# {Context Name}

{1-2 sentence context description.}

## Language

**Order**:
{1-2 sentence definition of what it IS.}
_Avoid_: Purchase, transaction
```

Bold referenced glossary terms (`**Order**`). Include only project-specific concepts (not generic programming terms) and exclude implementation details. Validate with `python3 tools/yoke_ctl.py validate-glossary GLOSSARY.md`.
