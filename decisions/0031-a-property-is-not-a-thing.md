---
title: "a property is not a thing: what is only said of an object is its attribute"
date: 2026-12-23
---

**Context.** `0027` lists the problem's things and makes them the objects. A design made that way listed a project's status
light as a thing beside the project, with a class that worked out its own colour. The owner accepted the other objects and
called this one ridiculous: the light is only a property of the project. The requirements talk about the light at length,
so a list made of the words they use most puts it among the things.

**Decision.** §0 separates the two: what is only said of a thing, and has no life apart from it, is that thing's attribute.
The attribute's type may be a small value (§4), but it is not one of the objects, and its holder works it out.

**Rejected.** *Dropping the small type for primitives* — colour and movement belong together. What was wrong was its place
among the objects, not that it has a type.
