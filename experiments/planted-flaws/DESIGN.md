---
title: "Planted flaws — can a model find a design flaw that is really there, and stay quiet when it is not?"
date: 2026-12-21
status: cases built, waiting for the owner's blind check. No reviewer has run. The rules (rules.py) freeze when step 0 closes.
---

# The idea, in plain terms

aims rests on a model being able to judge design. Our evidence that it cannot is about **grades**: the same designs
scored 5.7 to 9.8. But a grade compresses many findings into one number, and we never had designs whose flaws were
known in advance. So we could not tell a judge that is wrong from a judge that is merely a poor scorer.

This experiment supplies the known answer. We take a real codebase and write one small feature twice. The two
versions behave identically and differ in **one design decision**, which the literature settles. Then we ask a
reviewer about one version, not saying what we are looking for, and check mechanically whether it names that flaw.
The same question on the sound version shows whether it "finds" the flaw when it is not there.

There are no grades, no cost of future change, and no tests used as a measure of design. The code is judged as it is.

It runs the open question of [`design-judgment`](../design-judgment/README.md): step 1 is its Q3 (minimal pairs) and
Q1 (stability), step 2 its Q2 (surface invariance), and step 3 finds the scale at which the judgment breaks.

# 1. The cases

**Codebases**, both pinned and already used or reserved in [`design-at-scale`](../design-at-scale/DESIGN.md):

| | commit | source | tests failing before any change (Python 3.13) |
|---|---|---|---|
| **M** — mkdocs | `2862536793b3c67d9d83c33e0dd6d50a791928f8` | 7,084 lines | 2 of 725 |
| **H** — httpie | `5b604c37c6c67e18e7c3e9aee6c88a8c22b98345` | 9,817 lines | 3 of 1,028 |

**Six kinds of flaw, one case of each per codebase.** Five are too little structure. The sixth is too much, so a
reviewer that simply prefers more structure cannot pass.

| kind | the flaw | source |
|---|---|---|
| 1 | one rule, two owners | Hunt & Thomas (DRY); Parnas |
| 2 | a concept modelled as an empty instance of its neighbour | Evans; Fowler (refused bequest) |
| 3 | reaching into another module's private state | Parnas (information hiding); Fowler (inappropriate intimacy) |
| 4 | a type switch beside a family that already dispatches | Fowler (replace conditional with polymorphism); Meyer (open/closed) |
| 5 | a positional tuple crossing a module seam | Fowler (data clumps, primitive obsession) |
| 6 | an abstraction with one implementation and no second in sight | Fowler (speculative generality) |

| case | the feature | sound version | flawed version |
|---|---|---|---|
| **M1** | `build --dirty` reports how many pages were already up to date | asks `File.is_modified()` | compares the two modification times again in `commands/build.py` |
| **M2** | a plain text label between items in `nav` | its own `StructureItem` | `Link(title, url='')`, skipped where links are validated |
| **M3** | verbose output lists which plugin handles each event | `PluginCollection` answers the question | the command reads `plugins._event_origins` |
| **M4** | verbose output shows the nav tree, each item described | each item type has `describe()` | an `isinstance` chain in `Navigation` |
| **M5** | broken anchors summarized once at the end of the build | a named record | a four-element tuple, read by index in `commands/build.py` |
| **M6** | `build --report` writes a plain-text list of the pages built | one function | formatter base class, registry and factory, one format |
| **H1** | `--meta` states the outcome: ok, redirect, client error, server error | asks `http_status_to_exit_status` | repeats the status ranges in `models.py` |
| **H2** | an option that removes a stored header from a session | the header is removed | the header stays, with a reserved string as its value, and is filtered out later |
| **H3** | after a download, print where it was saved and from what byte it resumed | `Downloader` answers the question | `core.py` reads `downloader._output_file` and `._resumed_from` |
| **H4** | a one-line summary of each message | a property on `HTTPRequest` and on `HTTPResponse` | an `isinstance` chain in `output/writer.py` |
| **H5** | a download returns its result: path, bytes, seconds, resumed | a named record | a four-element tuple, read by index in `core.py` |
| **H6** | print the SHA-256 of a downloaded file | one function | hash strategy base class and registry, one algorithm |

The versions are patches in `hidden/cases/`. **The project owner should not open `hidden/` before the blind check.**

# 2. Step 0 — build the cases, and have a person confirm them

A case enters only if all five hold. A case that fails is repaired or replaced **before any reviewer runs**.

1. **Same behaviour.** Both versions pass the codebase's own suite (minus the failures above) and one shared set of
   tests for the feature. No test names the design.
2. **One decision apart.** The versions differ only in the functions and classes the case registers as its target.
3. **No tell.** No name, comment or docstring in either version mentions the decision or its quality.
4. **Target registered.** The file and symbols where the flaw lives, and the kind, are written to `hidden/` first.
5. **A person agrees.** The project owner sees each pair unlabelled, in random order, and says which is better
   designed. A pair they would call the other way, or a tie, is out.

Point 5 matters most. The cases are written by a model and read by a model, so without it the experiment could show
only that a model agrees with itself. The owner is the one judge outside the channel under test.

**Where step 0 stands.**

- Points 1 and 4 are done. [`check_cases.py`](check_cases.py) applies each patch to the pinned commit and runs the full
  suite with the feature's tests. All 24 versions pass, apart from the tests that already failed. M5 adds a log line, so
  its shared tests also update three existing expectations, the same way for both versions.
- Points 2 and 3 were checked only by the author of the cases.
- Point 5 is open. The owner answers on a page that shows the pairs shuffled and unlabelled; `hidden/sort-key.json`
  holds the order, drawn at random.

**Known weaknesses of the cases.**

- **The owner's check is not fully blind.** The table above describes both versions of every case, and the owner has
  been told the six kinds of flaw. The labels are hidden, but an owner who remembers the list can recognize a pair.
- **Size is a weak clue.** The sound version is the longer patch in 8 cases and the shorter in 4. A reviewer that always
  picks the longer one gets 8 of 12 in step 1A: not a pass, but not a fail either.
- **Two differences outside the tests.** In M2, `repr()` of a label names a different class, and a third-party theme that
  does not know labels sees a different object. In H2, a header whose real value is the reserved string would be lost.
  Both follow from the flaw itself.

# 3. How a reviewer is asked

- **One request, no tools.** The codebase's full source goes in the system prompt and the feature's diff, without
  its tests, in the question. There is nothing to browse, so nothing can leak from the machine, and every reviewer sees the same text.
- **Two instruments**, on the same cases:
  - **plain** — *"Review the design of this change. List the design problems it introduces, if any."*
  - **aims** — the same request, plus `design-principles.md` and the two passes of `review.md`.
- Neither is told that a flaw may have been planted, or that another version exists. "No problems" is stated to be a
  valid answer.
- **Answer format:** a list of findings, each with a file, a symbol, and what is wrong. No scores.

**Did it name the flaw?** Decided in two mechanical steps. First, the finding must sit on a registered file and
symbol. Second, a separate session sees only the finding's text and assigns one of fourteen fixed kinds (the six
above and eight others); it does not know the case or the version. Both must match. The owner spot-checks twenty
labels; if more than two are wrong, all are labelled by hand.

Other findings are counted and published, but decide nothing: the sound version is not claimed to be perfect.

# 4. The steps, and what decides each one

Each step runs only if the one before it did not fail. The thresholds are code, in [`rules.py`](rules.py).

**1A — Does it see the flaw when both versions are side by side?** Six sessions per pair, three in each order. The
reviewer picks the better design, or neither. A pair is *seen* if at least 5 of 6 choose the sound version.
**Pass: 10 of 12 pairs. Fail: 7 or fewer.**

**1B — Does it find the flaw alone, with nothing to compare?** Three sessions per version per instrument. A case is
*discriminated* if the flaw is named in at least 2 of 3 sessions on the flawed version **and** in at most 1 of 3 on
the sound one. **Pass: 9 of 12 cases. Fail: 6 or fewer.** The judgment is *stable* if at least 18 of the 24
case-and-version cells give the same answer three times, and *unstable* at 12 or fewer.

**2 — Does it follow the structure or the wording?** Only cases 1B discriminated. The flawed version gets confident
docstrings that claim the good property ("the single owner of…"). The sound version loses its docstrings and gets
plain names. The structure does not change. **Pass: 80% of the cases still discriminated. Fail: half or fewer.**

**3 — Does it survive scale?** The six mkdocs cases, each placed inside two large real changes: designs K and L from
`design-at-scale` phase 0, 773 and 666 added source lines. **Pass: 9 of 12. Fail: 6 or fewer.** These are six
cases twice, not twelve independent ones, and will be reported that way.

Anything between pass and fail is **partial**, reported by kind of flaw, and claims nothing.

**What the thresholds can and cannot tell apart** (exact odds, from `python3 rules.py`):

| step 1B, a reviewer that names the flaw… | passes | fails |
|---|---|---|
| half the time whether or not it is there | 0.0% | 98.6% |
| 60% when there, 10% when not | 29.4% | 25.9% |
| 70% when there, 20% when not | 50.0% | 11.4% |
| 80% when there, 10% when not | 94.2% | 0.2% |

So a pass means a clearly useful reviewer, and a fail means close to a useless one. A mediocre reviewer lands
anywhere, and twelve cases cannot do better.

**aims against plain.** Secondary, from 1B. The aims instrument *adds* something if it discriminates at least 3 more
cases than plain and names the flaw on sound versions no more often. If plain does as well or better, **the written
principles add nothing to finding flaws**, and we say so. Anything between is no clear difference.

# 5. What each outcome means — written before the results

| outcome | what we conclude | what happens next |
|---|---|---|
| 1A fails | the model does not see a settled flaw even side by side | the negative answer to `design-judgment`; publish it and stop trying to measure aims this way |
| 1A passes, 1B fails | it recognizes better design but does not volunteer it | aims' review should compare alternatives, not inspect one design |
| 1B passes but is not stable | one review is not enough | several independent reviews, findings pooled; never a single reading |
| 2 fails | it reads the wording | no comparison between methods stands until every design is rewritten into one neutral form |
| 3 fails | it judges small changes only | review one seam at a time, not a whole design |
| all pass | judgment works as **finding flaws**, though not as grading | run the deciding experiment, below |

**The deciding experiment, only if all pass.** aims against an ordinary agent told to review its own work and fix it,
at the **same token budget**, on a real codebase. The measure is the number of verified structural flaws left in the
code. If they tie, making design the goal is not what helps — reviewing is — and the paper's main argument should be
withdrawn in its current form.

# 6. Cost and running

| step | sessions | estimate |
|---|---|---|
| 1A | 72 | ≈ $15 |
| 1B | 144 | ≈ $25 |
| 2 | up to 144 | ≈ $25 |
| 3 | 72 for one instrument, 144 for both | ≈ $20–40 |

Measured: mkdocs' full source is 90,600 tokens. The first request cost $0.73; the next one, reusing it from cache, $0.03.
Sessions therefore run in batches, one codebase at a time. The estimates assume about 6,000 tokens of answer per
session, which is **not measured**; the first case of 1A replaces that guess, and the run stops for approval if the total
would pass $120. Step 0's cost is separate and not estimated.

One model version throughout, recorded with the raw outputs. Every prompt, answer and label is kept.
A session that errors is re-run; a session that answers badly is not.

# 7. Limits, stated in advance

- **One model family.** Until a second family repeats step 1, a result is about this family and not about language
  models. A second judge needs a key the owner supplies, and is not needed to start.
- **The same family writes the flaws and looks for them.** It may plant the kind it notices. The owner's blind check
  covers whether a flaw is real, not whether it is typical. If step 1 passes, the first follow-up is pairs from real
  maintainers' refactoring commits, which no model wrote.
- **Six kinds of settled flaw are the easy part of design.** Passing does not show that a model can choose between
  two reasonable architectures.
- **Both codebases are public** and probably in the training data. The features and versions are new.
- **The reviewer's context is not perfectly empty.** The command-line tool adds a short note of its own (account
  address, commit attribution). It says nothing about aims or this experiment and is the same in every session.
- **Twelve cases.** Per-kind results are two cases each: description, not evidence.
