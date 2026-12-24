---
title: "a redesign lists what the existing design can do and protects, then verifies nothing was lost"
date: 2026-12-24
---

**Context.** A project's design was restarted from a blank page because its objects were wrong. The objects came out right,
but protections the earlier design had were gone, among them that nobody approves their own work. By that project's own
account this was an oversight, not a decision. Nothing in aims asked for the comparison: the steps for entering an existing
codebase covered reading it, not checking the result against it.

**Decision.** Before redesigning, list the capabilities and protections of the existing design. Afterwards, verify the new
design against the list; only the owner's decision drops an item. The steps are in `discovery.md`, the check in `review.md`.

**Rejected.** *A rule about protections only, tied to simplifying* — the owner found it clumsy and asked for the general
form: capabilities as well as protections, in any redesign.

**Not tested.** No run has yet shown that the step prevents such a loss.
