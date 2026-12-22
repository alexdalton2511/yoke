---
name: trello-cards
description: Create Trello cards via the Trello MCP server with a Fibonacci story point estimate baked into the card title. Use when creating, estimating, or breaking down Trello cards or tasks.
---

# Trello Cards

Create Trello cards via the Trello MCP server with Fibonacci story point estimates baked into the card title.

> **Why title-based estimates:** Trello's Estimate Power-Up stores story points in Power-Up `pluginData`, which is not exposed by the Trello MCP server. Baking `[<points>]` into the title keeps estimates visible, sortable, and editable via MCP.

## Title Format

```
[<points>] <Imperative Card Title>
```

- **Allowed `<points>` (Fibonacci):** `1`, `2`, `3`, `5`, `8`, `13`, `21`
- **Examples:**
  - `[1] Fix typo in login error message`
  - `[3] Containerize Trolley server`
  - `[5] Set up Raspberry Pi deployment pipeline`
- If a card is estimated at `13` or `21`, suggest splitting it into smaller cards before creating unless the user confirms keeping it as-is.

## Process

### 1. Resolve board and list

1. Call `trelloReadBoard` (`action="list"`) to find the target board.
2. Call `trelloReadList` (`action="list_by_board"`, `boardId=<board ARI>`) to get available lists.
3. If the target board or list is ambiguous, ask the user before creating cards.

### 2. Assign Fibonacci estimates

- If the user provides story points, validate they are in `{1, 2, 3, 5, 8, 13, 21}`. If not, round/map to the nearest Fibonacci value and note the adjustment.
- If the user does not provide story points, propose a Fibonacci estimate per card based on scope, unknowns, and dependencies, and confirm with the user (or apply directly if they asked you to estimate).

### 3. Draft card details

For each card:
- **Title:** `[<points>] <Imperative Title>`
- **Description:**
  - Concise summary of scope / what "done" looks like
  - Acceptance criteria (bulleted checklist if helpful)
  - Dependencies (e.g., `Blocked by: <card name or URL>`) when applicable

### 4. Create cards

Call `trelloWriteCard` (`action="create"`) with `listId`, `name`, and `desc` (plus optional `due` / `pos`).

### 5. Report results

Return the target board's verbatim URL, the list name, and each created card's title and verbatim URL.
