---
title: "planted-flaws step 0: the owner's blind check"
date: 2026-12-22
status: round 1 closed, round 2 open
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

- In M1 and M3 the owner preferred a version the textbooks call flawed. For M1, repeating a rule in a named helper read as
  safer; for M3, reaching into a private field cost less than one more method. The literature settles the principle,
  not every instance of it.
- All four rejected pairs are on mkdocs; all six httpie pairs are in.
- H4 is in with a condition: the owner prefers its sound version as part of a larger system, and would prefer the other
  in a small separate piece. M6 likewise: its extra layer would be legitimate if it matched the rest of the system.
- **The check selects.** What remains are pairs where one person and the literature agree. The results will hold for
  such pairs only.

# Round 2

M7 to M10 replace the four, one for each kind of flaw that lost its mkdocs case. They are shorter, and each keeps one difference. The owner is
not told what they are; `hidden/sort-key-2.json` holds the order. **There is no third round.** A pair rejected now is
dropped, and the thresholds are recomputed for the number of cases left, before any reviewer runs.
