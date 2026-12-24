---
title: "the designer writes a level map as text and checks it; the same map draws the picture shown at the end"
date: 2026-12-24
---

**Context.** An accepted design said of itself that no link points up; set out in numbered levels, it had one. A drawing by levels
made that plain at once. The owner asked that the agent work this way to see whether the separations are clean, without having
to draw, and that the drawing serve only to show the final design.

**Decision.** Whoever designs writes a level map (`design-principles.md` §0): numbered levels, every link read from the declarations,
and a direction that follows from the numbers alone. The reviewer makes a map of their own and compares. `assets/level_map.py`
checks a map in that form and, on request, draws it for the user. The picture is an output, not a step of the design.

**Why.** A direction taken from numbers cannot be argued away, and one source for the check and the picture cannot disagree with itself.

Tried on existing designs with a cheap model (`experiments/rules-check/README.md`), it found the link the design denied.

**Limits.** The tool sees only links that were written. The placing of the objects is a judgement. The effect on a new design
has not been tested.

**Rejected.** *A picture for the owner to approve in every design* — the owner wants the agent to find the faults.
