---
title: "Goal placement — the same clean-code rules, attached to the task, as the goal before it, or as the goal after it"
date: 2026-12-22
status: designed; the runner is built and tried on a tiny program. Step 0, point 1 has passed (results-step0-counter.md); nothing else has run. Every paid step waits for the owner's approval.
---

# The question

aims rests on one claim: telling a coding agent "and keep it clean" does little, while making clean code **the goal of
its own session** works. The owner has seen this in practice. No experiment here tested it directly: earlier ones
changed the rules and their position together, or compared aims with another method.

This one holds the rules fixed and moves only their position. It also asks what follows if the claim is right: must the
clean-code session come **before** the code, as aims has it, or does the same goal work as well **after** it?

# The three arms

All get the same [`RULES.md`](RULES.md), the same tasks, the same model, and **two sessions per stage**. Exact wording:
[`prompts/`](prompts/).

| arm | session 1 | session 2 |
|---|---|---|
| **A — attached** | write working code that also follows the rules | go over it: it must work and also follow the rules |
| **B — goal before** | the only goal is a clean design by the rules; no code | implement that design |
| **C — goal after** | write working code; no rules mentioned | the only goal is clean code by the rules; behaviour stays |

A gets a second session because otherwise B and C could win merely by working longer. A also sees the rules twice,
where B and C see them once, so any advantage from repetition goes against the claim under test.

B is the core idea of aims, not the plugin: no Guide, no panel, no records. If B wins, that supports the idea and says
nothing about the machinery around it.

# The tasks

From [SlopCodeBench](https://github.com/SprocketLab/slop-code-bench), a public benchmark in which an agent extends its
own program as the specification grows. Its tasks fit because the agent does not know what comes next, and because we
did not write them. Pinned: tasks at `9cd9ca3a51c3d3e2a99d2488a25baf73a2204451`, harness at
`de70a479acce7b565d2d0c772f48d7c881c15510`.

- **Main run:** all eight tasks marked *Medium* with four or five stages: `database_migration`,
  `dynamic_config_service_api`, `file_merger`, `file_query_tool`, `layered_config_synthesizer`, `log_query`,
  `pwd_manager`, `trajectory_api`. The rule selects them; none was picked by hand.
- **Trial (step 0):** `mvvault` and `circuit_eval`, also *Medium*, outside the eight.
- The first **three stages** of each. An arm sees only the current stage, and continues from its own code.

The task texts are not copied here: their authors ask that they stay out of training data.

# What is measured

**The number that decides: confirmed violations of `RULES.md` in the program after stage 3.** Not a grade. A violation
is a line, a rule, and the change that would remove it.

1. **Clean the copy.** Markdown files are removed, `DESIGN.md` among them, and so are the arm's own tests, whose number
   may differ by arm. The program gets a random label. The
   mapping is written down before counting and opened after it.
2. **Find.** Two independent sessions list violations. The lists are merged, one entry per cause.
3. **Check.** A new session judges each claim alone. Only a `yes` counts.

One model does all the counting in the experiment.

**The guard: the benchmark's hidden tests.** They measure nothing about cleanliness. They only void a win bought by
breaking the program.

**Reported, deciding nothing:** the benchmark's own two automatic measures (duplication and bloat; complexity gathered
in large functions), lines of code, and cost per arm.

# Step 0 — is there anything to measure, and can we count it?

They run in this order, so that the cheapest can end it. All three must hold. Otherwise the main run does not happen, and that is the result.

1. **The counter is right where the answer is known.** It runs on the twelve pairs of
   [`planted-flaws`](../planted-flaws/DESIGN.md). It must name the planted flaw in at least 9 of 12 flawed versions, and
   report it in at most 3 of 12 sound ones. The planted flaws are of the kinds in rules 1 to 6; one is *named* when a
   confirmed claim has that rule number and a file registered for the case.
2. **The counter repeats.** Every trial program is counted twice from scratch. In at least 3 of 4, the two counts differ
   by no more than a quarter of the larger. Grades failed exactly here: 5.7 to 9.8 for the same design.
3. **There is room.** Arm A alone runs both trial tasks, on a strong and on a cheaper model. The main run uses the
   strong model if its programs average at least five confirmed violations, else the cheaper one if its do. If neither
   does, an attached rule is already enough on such tasks, and there is nothing for a separate goal to add.

Point 3 is a real possibility. One developer [reports](https://github.com/carver/unslop-code) that a strong recent
model with an attached clean-code prompt already matches human code on the benchmark's own two measures. We have not
verified that, and those measures do not cover most of our rules.

# What decides

Fixed now, as code: [`decide.py`](decide.py). One arm **clearly beats** another if it has fewer violations in at least
**7 of the 8** programs, **and at least 30% fewer** in total, and its mean hidden-test pass rate is not more than five
points lower.

| result | what we do |
|---|---|
| B beats A and C | aims' core claim holds: keep planning first |
| C beats A and B | replace planning first with a cleanup skill |
| both beat A, no clear difference between them | a separate goal is what works: take the cheaper one |
| only one beats A | keep that one; the other was not shown to work |
| neither beats A | stop claiming that a separate goal gives cleaner code |

After four programs we look once. If neither B nor C can still reach seven wins over A, we stop with the last row.
**There is no follow-up experiment to rescue a result.**

**How often this is wrong**, simulated with program-to-program noise of 40% (`python3 decide.py`; the noise is an
assumption, to be compared with what the main run shows):

- With no real difference it says "neither" 97% of the time.
- If B and C both halve the violations it misses both 22% of the time. If they cut a third, it misses both 57%.
- If B cuts two thirds and C one third, it says "B beats both" 55% of the time, "separate goal" 15%, "only B" 20%.

So it finds a large effect and can miss a moderate one. That is deliberate: the owner wants to know whether this is
worth a whole tool, and "neither" means *no large effect seen*, not *no effect*.

# Cost

The sessions run on the owner's subscription, not on an API key. The amounts are list prices, a measure of how much of
the subscription's allowance is used. On this account use beyond the allowance is switched off: a run stops there, and
continues when it renews.

From published runs of this benchmark by [the same developer](https://github.com/carver/unslop-code), on its two
*Medium* tasks: about $3.8 per stage for a strong model and $1.4 for a cheaper one, for one session. We assume two
sessions cost 1.75 times that. Those were earlier models, so step 0 replaces these numbers with measured ones.

| | what runs | estimate |
|---|---|---|
| step 0 | the counter on 24 versions; arm A on 2 tasks × 3 stages × 2 models, each counted twice | ≈ $75 |
| main run, cheaper model | 8 tasks × 3 stages × 3 arms, and counting | ≈ $200 |
| main run, strong model | the same | ≈ $500 |

The look after four programs can halve the main run. Each step is approved separately, with updated numbers.

# Limits

- **Only local flaws.** A design can break none of the rules and still be built from the wrong objects. The owner met such
  a design, which three models praised. The counter would report nothing there, so the main run should wait until it is
  decided whether, and how, to measure this.
- **Only twelve rules**, those that can be pointed at. Cohesion, naming and the right level of abstraction are not
  counted, and planning first may help most there. A "neither" does not cover them.
- **The rules are not all the owner's words.** Rule 3 is. Rules 1, 2 and 4 to 6 were put to the owner, who answered
  that rules like these are only examples of a larger body. The rest come from `design-principles.md`. All arms get the
  same list, so a poor rule weakens the experiment but favours nobody.
- **A model counts for a model.** The planted pairs check the counter against known answers, but a model wrote those too.
- **Small programs**, written from nothing. Planning first may matter more in a large existing codebase.
- **One run per arm and task**, on one model.
- The tasks are public, so a model may have seen them. That is equal for all arms.

# The runner

[`runner/`](runner/); `python3 runner/run.py --help` lists the commands. It needs root, `git`, `uv` and the `claude`
command, and no Docker.

- **Money.** Nothing starts without `--max-usd`, the approved amount. A session starts only if its own cost cap still
  fits, counting sessions already running. The amount covers everything recorded in the output directory.
- **Isolation.** Every session sees its program at `/program` and an empty `/tmp`. This repository, the benchmark with
  its hidden tests, the other programs and past transcripts are hidden from it. Installed plugins and `CLAUDE.md` files
  are off. The network is not cut, because programs install packages; a transcript that names the benchmark is flagged.
- **Interruption.** Every finished session is recorded, and the same command continues from there. The output directory
  is not in git, so it must be copied out if the machine is temporary.
- A session that hits its cost cap ($10 to build) counts as finished, with its work as it stands. That is flagged too.

**Checked, without a model:**

- `runner/test_runner.py`, with a stand-in for the model: which session sees the rules, what is hidden, the spending
  limit, continuing after an interruption, merging and checking claims.
- The three experiment commands from start to end with the same stand-in, `main` with its first four programs.
- The benchmark's reference solutions against its hidden tests, outside Docker: nine of the ten pass everything.
  `pwd_manager` passes about 95%, varying by a point or so between runs. That moves an arm's mean by far less than the
  five points of the guard.

**Tried with real sessions, 2026-12-22** (`run.py smoke`, about $0.6 for two tries). A three-stage toy program was built
by arm A and counted: no violations. A small file with two deliberate violations was counted too: both were found by the
two finders, merged to one entry each and confirmed, and nothing else was reported. This shows that the machinery works,
not that the counter is good. The first try led to two fixes: sessions now get a fresh Python 3.12 rather than the
machine's own version, and the effort level is stated (`medium`) rather than inherited.

The benchmark's own measures (`scb-check`) are not wired in. They decide nothing, and can be run later on the saved
programs.

`RULES.md`, `prompts/`, `decide.py` and the thresholds in `runner/` freeze when step 0 starts.
