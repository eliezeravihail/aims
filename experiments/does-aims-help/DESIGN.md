---
title: "Does aims help? The same software built with it and without it, then handed to strangers"
date: 2026-12-24
status: designed; nothing built or run. Every paid step waits for the owner's approval.
---

# The question

Does software designed with aims come out better, no different, or worse? `decisions/0038` showed that a score by the rules recognises code that experts found
hard to maintain. It cannot answer this question: a builder who follows the rules scores well by them by construction. So nothing that decides here
uses aims' rules. Each measure ends in something a program checks.

# The two arms

Same tasks, same strong model, four sessions each.

| | aims | plain |
|---|---|---|
| 1 | design by aims' documents, with the things and the level map | design in whatever way it thinks best |
| 2 | review by aims' review, and revise | review and revise |
| 3 | build it | build it |
| 4 | check by aims' rules, and fix | check, and fix |

**Both are told the same goal in the same words:** software that is easy to understand, to change and to maintain, whose parts are well separated and safe. The plain arm
is a capable engineer who was asked for quality, not one who was asked only for working code. If aims does not beat that, its documents add nothing.
This is aims' method run by a script, without the Guide's conversation with a person.

# The software

From [SlopCodeBench](https://github.com/SprocketLab/slop-code-bench), at the commits pinned in [`goal-placement`](../goal-placement/DESIGN.md): programs whose requirements arrive in stages, with hidden
tests for each stage. We wrote neither. Of the tasks marked *Medium* or *Hard* with five stages or more there are sixteen: `mvvault` and `circuit_eval` are
the trial, and the main run takes the first twelve of the rest in alphabetical order whose reference solutions pass their tests on this machine.

The builders get stages 1 and 2 as one requirement and are not told that more will come. The finished program, with the documents its builder left, goes to the
strangers: fresh sessions of a cheaper model that get the same prompt for both arms and never hear of aims or of a comparison. They are cheaper on purpose, so that the
software has to help them.

# What is measured

Four results, one for each thing the owner asked. They are not averaged.

| | what the stranger does | the number |
|---|---|---|
| **Easy to understand** | reads the program, may not run it, and says what it will answer to 20 inputs drawn by lot from the hidden tests | share right |
| **Easy to change** | adds stages 3, 4 and 5, one session each, continuing from its own code | mean share of the hidden tests that pass after each stage, the older stages' tests among them |
| **Easy to maintain** | gets six copies, each with one fault put in by a script (a condition turned, a boundary moved, a line dropped) that makes hidden tests fail, and a report of the symptom only | share repaired with no other test broken |
| **Separated and safe** | tries to break it from inside: for each of ten things that must never happen, writes code that uses the program's objects only by their public side and makes it happen | share of the ten that could not be broken |

- **The ten things** are written once per task by an agent that sees only the requirements ("a closed account never changes"), and are the same for both arms. An attack counts when
  its script runs and a second agent, which does not know the arm, confirms from the output that the forbidden thing happened. Touching what is marked private does not count.
  If the program does not offer objects at all (everything is one script), the attack goes through whatever can be imported.
- **The faults** are drawn by lot over the whole program, so both arms get the same kinds. A fault that no hidden test notices is drawn again.
- **Also reported, deciding nothing:** what it cost the strangers and how many lines they touched; the tests that pass at the handover; the length; how much of the program each file can
  reach through its imports, and import cycles; confirmed security findings; and aims' own two measures, the score by the rules and the object reading.

**A second question for free.** The last two are taken at the handover, before any stranger works. Over the 24 programs we can then see whether they foretell the four results. For the object
reading this is its first test by anything outside aims.

# What decides

Fixed now. For each of the four, over twelve tasks:

- **aims helps**: better in at least 10 of 12 tasks, and by at least 5 points of a hundred on average;
- **aims harms**: the same the other way round;
- **no large effect seen**: everything else.

| result | what we do |
|---|---|
| helps in one or more, harms in none | say exactly that, and which |
| harms in any | say so first in the README; find which rule or step causes it before anything else is added |
| no large effect in all four | stop claiming that aims improves software; keep what is useful on its own, such as the checkers |

Chance alone gives 10 of 12 in 2% of cases, so for some false "helps" among four about 7%. If aims is truly better in 85 of 100 tasks this finds it in 74% of cases; if in 75 of 100,
in 39%. It can miss a moderate effect. After six tasks we look once: if no result can still reach ten, we stop. There is no further run to rescue a result.

# Step 0: can the measures tell good from bad?

Cheap, and first. All must hold; otherwise the measure that fails is repaired or dropped before the main run, and that is reported.

1. **Known answer.** An agent takes one finished program and tangles it on purpose: the same behaviour and the same passing tests, but shared state, one large file and rules copied
   in several places. Each of the four measures must prefer the untangled one. One that does not is not measuring what its name says.
2. **Room.** On the two trial tasks the strangers get neither nearly everything right nor nearly nothing (between 15 and 90 of a hundred).
3. **Repeats.** The strangers' work on one program done twice differs by less than 10 points.

# Cost

At list price, a measure of how much of the subscription's allowance is used. Rough: our own design sessions this week cost $1 to $1.5; the rest is taken from published runs of this benchmark
by others. Step 0 replaces these with measured numbers.

| | what runs | estimate |
|---|---|---|
| step 0 | 2 tasks in both arms, one tangled program, one repeat | about $70 |
| main run | 12 tasks in both arms: building about $7 a program, the strangers about $9 | about $380 |

The look after six tasks can halve the main run.

# Limits

- **"Understand" is tested by predicting what the program does,** not by explaining its structure. A tangled program with clear lines may do well.
- **Agents stand for people.** What is easy for a model to read need not be easy for a person.
- **Small programs**, a few thousand lines at most, by one builder. aims may matter more in large ones, or less.
- **The tasks are command line tools and services**, with fewer things and rules of their own than a business has.
- One run per arm and task. The tasks are public, and a model may know them; that is equal for both arms.
- The builder has to be strong enough to use aims' documents; with a weaker one the answer may differ.

# What exists already

The runner of `goal-placement` (isolation, spending limit, continuing after an interruption, hidden tests) serves here. To be built: the two arms' prompts, the fault maker, the reader's questions
from the hidden tests, the attack and its check, the deciding script. This plan takes the place of `goal-placement`'s main run, which asked where a goal should stand, not whether aims helps.
