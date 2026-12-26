---
name: trello-cards
description: Create Trello cards via the Trello MCP server with a Fibonacci story point estimate baked into the card title. Use when creating, estimating, or breaking down Trello cards or tasks.
---

# Trello Cards

Bake `[<points>]` into card titles because Trello MCP does not expose Estimate Power-Up `pluginData`.

1. **Resolve Board & List**: Call `trelloReadBoard(action="list")` and `trelloReadList(action="list_by_board", boardId=...)`; ask if ambiguous.
2. **Format & Validate Title**: Run `python3 tools/yoke_ctl.py trello-title <points> "<Imperative Title>"` (rounds to `{1, 2, 3, 5, 8, 13, 21}` and sets `split_recommended` for `13`/`21` — ask before keeping unsplit).
3. **Draft & Create**: Call `trelloWriteCard(action="create")` with `listId`, `name`, and concise `desc` (scope, AC checklist, `Blocked by:`).
4. **Report**: Return verbatim board URL, list name, and each card's title and verbatim URL.
