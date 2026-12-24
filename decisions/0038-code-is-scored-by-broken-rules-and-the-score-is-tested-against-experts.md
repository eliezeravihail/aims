---
title: "existing code is scored by the rules it breaks, and the score is tested against ratings by professionals"
date: 2026-12-24
corrects: "0012, which held that no external judgment of quality exists"
---

**Context.** The owner put it as two sides of one coin: the rules guide the design of new software, and the same rules should say how existing
software stands. But a measure made of our own rules cannot show that the rules are right.

**Decision.** The score is the sum of verified findings by severity (`rules-check.md`). It counts as a measure only as far as it was tested against
judgments made without us; the first test is [`experiments/expert-rated-classes/`](../experiments/expert-rated-classes/README.md). A
change to the rules or the weights is tested on classes not used before.

**Why.** "Was this rule broken, and where" can be checked by another reader; "how good is it from 1 to 10" cannot. In the test the score picked the harder
class of two in 22 pairs of 24, where length picked 10.

**Rejected.** *Showing that aims improves software by its own score* — a designer who follows the rules scores well by construction.
*The number of lines as a control only in words* — over all classes it looked like a good measure, so pairs of equal length are the test.

**Limits.** Single classes only. The rules did not clearly beat the model's own judgment as a measure. Nothing outside tests the objects and levels yet.
