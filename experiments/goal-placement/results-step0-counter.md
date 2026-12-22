---
title: "Step 0, point 1 — the counter names the planted flaw in 11 of 12 flawed versions and in none of the 12 sound ones"
date: 2026-12-22
status: passed (needed 9 and at most 3)
---

One run of the counter (two finders, a merger, a checker per claim) on each version of each pair in
[`planted-flaws`](../planted-flaws/DESIGN.md), inside the full source of mkdocs or httpie. About $10 at list price.

| | flawed (12) | sound (12) |
|---|---|---|
| the planted flaw is named, as scored by the runner | **11** | **0** |

**The one miss is an error of the runner, not of the counter.** On H6 both finders named the planted layer, and the
checker confirmed it, but one wrote the file as `/program/httpie/checksums.py` and the runner compared it with
`httpie/checksums.py`. Read by hand it is 12 of 12. The runner now accepts both forms; the recorded score stays 11.

- **It repeats.** In all 12 flawed versions each of the two finders named the flaw separately.
- **Other claims.** Eight other claims were confirmed: six in sound versions, two in flawed ones. They were not
  judged by a person. Some may be real flaws of the cases, which were never claimed to be perfect.

# What this does not show

- **The counter knew what to look for.** Rules 1 to 6 are the six kinds of flaw that were planted. This shows it can apply
  a stated rule to a place in real code. It does not show that it would notice a flaw nobody named.
- **All twelve flaws are local**: each sits in a few lines. Nothing here tests whether a model sees that a whole design is
  built from the wrong objects. The owner has since described such a case, praised by three models, and `RULES.md` has no
  rule that would catch it.
- The flaws were written by a model of the same family.
