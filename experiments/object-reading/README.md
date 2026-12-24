---
title: "The object reading: do two readers count the same, and do they find faults that were put in?"
date: 2026-12-24
---

**Question.** Do two separate readers, using the reading in `measurement.md` (`decisions/0037`), give the same counts, and do they find
faults put into a design on purpose?

**Setup.** Three designs of one real product, for the same requirements: two early ones and a later one made with aims' newer rules. A fourth, a cargo-shipping
design after a textbook, is a control for another problem. The fixed list was written once per problem. A cheaper model read; the readers got the designs
under neutral names and were not told what anyone thought of them.

| design | things | objects | needs | links | words | steps |
|---|---|---|---|---|---|---|
| later | 1 of 11, 1 of 11 | 0 of 22, 0 of 22 | 0, 0 of 46 | 2, 2 of 33 | 2, 2 of 22 | 0, 0 of 24 |
| early, layers | 7 of 11, 7 of 11 | 5 of 18, 5 of 18 | 1, 0 of 46 | 0, 0 of 7 | 0, 1 of 18 | 1, 1 of 24 |
| early, modules | 5 of 11, 5 of 11 | 2 of 22, 2 of 21 | 5, 4 of 46 | 2 of 22, 2 of 15 | 1, 0 of 22 and 21 | 0, 1 of 24 |
| control | 0, 0 of 8 | 0, 0 of 18 | 1, 1 of 21 | 1 of 21, 1 of 19 | 0, 0 of 18 | 1, 1 of 12 |
| control, damaged 1 | 1, 0 of 8 | 2 of 18, 2 of 16 | 0, 1 of 21 | 5 of 19, 5 of 23 | 0, 0 of 18 and 16 | 0, 1 of 12 |
| control, damaged 2 | 0, 0 of 8 | 1, 0 of 18 | 2, 2 of 21 | 1 of 19, 1 of 21 | 1, 1 of 18 | 2, 2 of 12 |

- **Faults put in on purpose**, three in each damaged copy: both readers found five of the six, and one reader the sixth (a thing
  dissolved into another's fields). The readers were not told that anything had been put in.
- **It agrees with itself** in the first two rows, down to the names of the things. The later rows differ by at most one fault.
- **The links alone would have misled:** the design of layered operations has none that is broken.

**Limits.** The model that wrote the method also wrote the fixed list, after seeing the designs, and chose the faults, so they are of the kinds the
method looks for. Its owner's impressions of the three designs were quick looks on a phone, are not a measure, and are not used here. Nothing
shows yet that a design with better counts is better to work with. The denominators of
objects and words were changed after the readings (small values are no longer counted, so that adding them cannot thin out the faults); no
order changed.

# Then: an engine designed with the level map, against the one before it

The same product designed again from nothing, by the same model and procedure as the later design above, now with the level map, the two causes of a violation (`0036`)
and `rules-objects.md`. The fixed list was written by an agent that saw only the problem. Two readings each:

| design | things | objects | needs | links | words | steps |
|---|---|---|---|---|---|---|
| new | 1, 0 of 12 | 0, 0 | 0, 0 | 0, 0 of 32 and 45 | 0, 0 | 1, 1 of 38 |
| before it | 2, 3 of 12 | 0, 0 | 0, 0 | 3, 3 of 25 and 38 | 2, 2 | 3, 1 of 38 |

The added rules are followed. That is all it shows: the designer had the rules that the reading counts, and each design is one run.
