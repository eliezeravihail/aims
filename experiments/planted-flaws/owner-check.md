---
title: "planted-flaws step 0: the owner's blind check"
date: 2026-12-22
status: round 1 closed, round 2 dropped
---

# Round 1

The owner saw the twelve pairs shuffled and unlabelled and chose A, B or no difference. The order is in
`hidden/sort-key.json`, committed before the answers.

**Eight pairs are in:** H1, H2, H3, H4, H5, H6, M2, M6. The owner preferred the version registered as sound.

**Four are out:**

| case | the owner chose | the owner's reason |
|---|---|---|
| M1 | the version registered as flawed | "safer" |
| M3 | the version registered as flawed | "involves fewer parts and is still readable" |
| M4 | no difference | "both are rather clumsy" |
| M5 | no difference | "hard to understand the example, too long for me" |

Someone who chose A or B at random on ten pairs would agree on eight or more 5.5% of the time.

**What this shows.**

- **It measured a general impression, not a verdict on the planted decision.** The owner explained afterwards that they
  read unfamiliar code without tracing details, and judged whether it looked tidy, readable and free of oddities. In M3
  they had not noticed the access to a private field; they did not weigh it and accept it.
- So a rejection here does not show that the flaw is not one, and an agreement does not show that the owner saw the
  flaw. Point 5 of step 0 is weaker than `DESIGN.md` assumed, for the eight pairs that are in as well.
- All four rejected pairs are on mkdocs; all six httpie pairs are in.
- H4 is in with a condition: the owner prefers its sound version as part of a larger system, and would prefer the other
  in a small separate piece. M6 likewise: its extra layer would be legitimate if it matched the rest of the system.
- **The check selects**, and by first impression: what remains are pairs whose sound version also looks better at a glance.
  That makes them easier than flaws in general.

# Round 2 — dropped

M7 to M10 replace the four, one for each kind of flaw that lost its mkdocs case. They were ready to be shown blind, but
the owner said there is no need to go through examples when the rules themselves can be asked about, and gave the first:
knowing another object's private member is always forbidden, unless there is no other way at all.

So M7 to M10 were confirmed by nobody, and whether any pair is a clean instance of its rule remains the author's claim.
