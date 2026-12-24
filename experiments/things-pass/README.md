---
title: "The things pass, tried blind: it condemned one of two bad designs that the older review had called sound in structure"
date: 2026-12-23
status: partly met; the bar set before the run asked for both
---

**Question.** Does a reviewer who has not been told anything find that a design is built from the wrong objects, using
the rules added in [`decisions/0027`](../../decisions/0027-objects-are-the-problems-things-and-that-is-a-precondition.md)?

**Setup.** Three designs, declarations only, each with its requirements. Two are successive designs of one real product
that its owner judged bad (the first of modules, the second of layers). The third is a control: a cargo-shipping design
after a well-known textbook example. Each was reviewed three times with the review documents from before `0027` and three
times with those from after it: 18 separate sessions, one model, about $5 at list price. The designs' praise of themselves
was removed. The answer was one of: sound, local changes, start over.

**Bar, set before the run.** New rules: "start over" at least 2 of 3 times on *both* bad designs, and at most once on the
control. Old rules: at most once on each bad design.

| "start over" | old rules | new rules |
|---|---|---|
| bad design, layers | 0 of 3 | **3 of 3** |
| bad design, modules | 0 of 3 | **0 of 3** |
| control | 0 of 3 | 0 of 3 |

- **Layers: the change works on this case.** With the old rules every reviewer wrote that the structure holds or fits.
  With the new ones, every reviewer gave the owner's own reason: the central things have no objects, and lists of
  operations stand in their place.
- **Modules: half.** Every reviewer with the new rules named the central thing as a missing object, at the top severity.
  With the old rules it was one gap among others, a severity lower. But all three wanted it added to the structure rather
  than the structure redone, since most of the other objects are real things. None said that the relations are tangled.
- **Control: not condemned.** The new rules do not simply reject everything.

# Then: the same product designed again, with the new rules

A session that saw neither earlier design got the requirements and the rules, now with `0028` to `0030`, and went through one
review and one revision (about $3). Its objects are the product's own things; it has no link upwards and four sideways,
each with its reason. **The owner, who had rejected both earlier designs, judged its objects and relations
right, with one exception**: a property of the central object was listed as an object of its own (`0031`). That was the
judgment on a short summary of the design, not on every declaration.

- The model that ran this trial thinks the central object is too large (37 operations, some only passing on).
- This is one design, and the owner knows how it was made. The earlier two came from another session and another prompt, so the
  rules are not the only difference. No design was made with the old rules and this prompt to compare.

# Limits

- **The owner's verdicts are not a measure.** They later said that these were quick looks on a phone at whether things seemed messy. Every "agrees with
  the owner" above says no more than that.
- **The rules were written after seeing these two designs.** Finding the fault here is the least they should do; it does not
  show that they find it in a design nobody had seen.
- One product, one control and one model. Reviewers may recognise the control's textbook origin.
- Every reviewer opened the design before reading the method, so none listed the things first, as the pass asks.
- The table is about reviewing only. The review was not run again with `0028` to `0030`.

The product's material belongs to its owner and is not kept here, so this run cannot be repeated from the repository.
