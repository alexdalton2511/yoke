---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

After completing each vertical slice (tests passing and typechecked), pause, summarize the slice, and wait for user review and approval before starting the next slice.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.