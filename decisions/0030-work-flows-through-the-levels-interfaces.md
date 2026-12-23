---
title: "work flows through the interface each level offers the one above, and as little as possible inside a level"
date: 2026-12-23
---

**Context.** `0028` says which objects may know each other and `0029` what each level may speak of. Neither says how a piece
of work travels. A design can keep both and still be hard to follow, when callers reach past a level to an object inside
it, or when the work wanders between peers. The owner asked for the flow to go through each level's interface towards the
one above it, and as little as possible inside the level.

**Decision.** §0's rule on relations says so, and the things pass marks each step of its scenario as going through an
interface or moving between peers.

**Rejected.** *Reading it as "every call must cross every level"* — that produces levels that only pass calls on, which `0029`
counts as a fault. A level that has nothing to say is removed, not walked through.

**Not shown.** Untested, like `0028` and `0029`.
