---
name: to-spec
description: Turn the current conversation context into a specification file and publish it to the project issue tracker. Use when user wants to create a PRD from the current context.
---

This skill takes the current conversation context and codebase understanding and produces a PRD. Do NOT interview the user — just synthesize what you already know.

Issue tracking is currently done in JIRA and will be made available via MCP at a later date. For now, this skill should produce a markdown document in `docs/specs/` for the developer to interact with locally.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the PRD, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can.

Check with the user that these seams match their expectations.

3. Write the PRD using `./SPEC-FORMAT.md`, then create it in `.docs/PRDs/`.