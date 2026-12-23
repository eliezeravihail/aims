---
title: "the objects are the problem's things, their relations are the problem's relations — and both are preconditions"
date: 2026-12-23
---

**Context.** A design made with aims, for a real product, was judged plainly bad by the owner: its objects were not
real, it was not object-oriented, and the relations were tangled "like spaghetti". Several models asked about it had
praised it with small remarks. The design had one class of operations per topic, an object per rule, and layers that
passed calls on. The product's central thing appeared only as an identifier and a view. A second round answered the
tangle by moving the links into those layers, which made the drawing tidier and the design worse.

aims had the right items ("rich domain model", "concept fit") but only as quality items in §4. The one item about
where a rule lives, "one owner per rule", was a precondition. A design can meet that one by turning every rule into
an object, and this design opened by stating it. No step in the method asked which things the product is about.

**Decision.** `design-principles.md` §0 opens with two preconditions: the objects are the things the problem is
about, and the relations between them are few and are the problem's own. "One owner per rule" now says who the owner
is: the thing the rule is about. The Worker lists the things before any interface. The reviewer lists them from the
description *before opening the design*, then runs the **things pass** first (`review.md`), which counts missing
things, objects that are no thing, tangled relations and steps with no doer.

**Rejected.** *Leaving it a quality item* — it was there, and it lost to the precondition. *Forbidding names such as
`Manager` or `Actions`* — renaming passes such a check and changes nothing. *Asking more generally whether the design
is good* — that is the question that drew the praise.

**Consequence.** A design built from the wrong objects is now BLOCKED rather than marked down, so grades given before
this are not comparable with later ones. Adapting existing code is held to it only for what the change adds.

**Not shown.** This rests on one design, and its judge had already said it was bad when the cause was named. Whether a
reviewer who has not been told finds it with this pass, and whether a Worker given these rules designs better, are
both untested.
