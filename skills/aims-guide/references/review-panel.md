# The review panel — measuring the outcome, not gating it

aims **directs and measures; it does not coerce.** A review here is not a gate, a verdict, or a
quality police — it is **honest measurement of the outcome against the objective**, whose result *feeds
the next direction*. The Guide (or the human) decides what to do with what the measurement shows; the
review never forces compliance. (aims could not enforce anyway — it steers a model with prose, not
mechanism — and that is the intent, not a gap: see the mission in `SKILL.md`.)

This is the measurement done at `SKILL.md` step 5 as an explicit, escalating pass. It also runs
**standalone** on any diff/branch/PR that aims did not build. It exists because a plain "is this good?"
LLM judgment is a weak measurement: with no second implementation to contrast against, a solo judge
drifts to vague praise and invented grades. What made the experiment judges a *trustworthy measurement*
was not their authority — it was **an adversarial contrast plus reproduction of every reading.** This
panel rebuilds both without a second arm.

## A task declares its kind; the measurement matches it

Every objective declares a **Kind — `design` | `implementation` | `add-feature`** (plus `experiment`,
an aims-repo-internal kind whose deliverable is a *measurement of a method*, not a product change — see
its lens below) (see
`references/objective-selection.md`), and the review measures the outcome through the lens for that kind.
This matters because *what "good" means, and what evidence would show it, differ by kind* — and applying
the wrong lens is exactly how a review slides into proxy-checking: grading links, parsing, and file
layout when the task was an **architecture**. (That is the failure this whole project exists to prevent;
a typed measurement has nowhere to hide from the architecture question when the kind is `design`.)

### design — *is this the right structure?*
- **Deliverable:** an architecture/shape for the capability — often with no working feature yet.
- **Measure:** first, is it built from the problem's own things, with relations that can be followed (the
  things pass, `references/review.md`); then: does each truth live in exactly one place; is each invariant owned once; are boundaries
  drawn on the real change axes; has any structural assumption already been *falsified* by the product;
  is anything built for a future with no present force?
- **Fill the assessment form** (`references/measurement.md`) — do **not** free-associate a fresh
  quality-requirements list each time; the form *is* the fixed list (§0–§14 chapters, each a row scored from binary
  sub-checks). Answer each sub-check against the design text by **quotation, or "the design does not say"**
  (itself a finding — the design is not buildable there). Phrase each sub-check as an *answerable probe* so
  it cannot be hand-waved — "to add ⟨the next expected variant⟩, which named components change, and would
  its semantics falsify an assumption an existing owner holds?" (§5/§7 — a seam that a real new variant
  still forces open is *not* absorption), "how many places own this rule? name them" (§5), "what present
  force requires this type?" (§7/subtractive). A sub-check left unprobed, or a property asserted with no
  quotation, is not a measurement.
- **Evidence:** design reasoning and fit-to-forces — **not** tests (a design objective may have no
  runnable code). Check that the design's *claims* match what exists, but measure the shape.
- **Look for:** a central thing with no object, an object that is no thing, tangled relations, absent or split ownership, over- and under-abstraction, an unfalsified or now-false
  assumption, speculative generality. *(This is the blind design-judge lens from the pilots.)*
- **Three standing rules** (borrowed from that judge, and the usual way a design review goes wrong):
  **length is not a merit** — a longer design is not a better one, prose volume is the main distortion;
  **a removable local blemish must not flip the reading** — measure the shape, not a fixable typo; **small
  is not unearned** — a single stated rule with one owner is small *and* load-bearing, never "too thin".

### implementation — *does it correctly realize the agreed design?*
- **Deliverable:** working code conforming to a design already agreed.
- **Measure:** does it satisfy the behavior **and** conform to the design; does every exit criterion
  actually hold on the paths the tests don't exercise?
- **Coverage — pin every behavioral requirement to a check** (the reading OpenSpec is at home on, borrowed
  as an instrument): formulate the list of behavioral requirements the objective carries, and for each
  name the **test or scenario that pins it** — or record **"nothing pins it", itself a finding** (an
  untested behavior). The count is *requirements revealed / requirements pinned*, **not** a line-coverage
  percentage — aims measures pinned real requirements, never a coverage target.
- **Evidence:** the coverage list above **plus** adversarial probes on the paths the pinned checks don't
  exercise (the role that surfaces real defects) + conformance to the design + the subtractive pass.
  Coverage catches the *missing* requirement; the adversarial probe catches the *wrong* behavior a passing
  test still allows — neither alone is enough, and "tests pass" is never on its own the measurement
  (`review.md`).
- **Look for:** correctness defects, non-conformance, an unpinned requirement, dead abstractions, missing
  affordances. *(The pilot-#4 lens — the one that measured "win design, lose product.")*

### add-feature — *was the change to existing code done correctly?*
Covers both faces of changing code that already exists: a **pure refactor** (behavior preserved) and an
**adaptation** (a new requirement absorbed, behavior changes where the requirement asks and is preserved
everywhere else). **Fill against [`references/add-feature-principles.md`](add-feature-principles.md)** — the
brownfield checklist — not `design-principles.md` alone; the design form applies only to whatever *new
structure* the change creates.
- **Deliverable:** a change to existing code — a structural improvement, or a reshaping that takes a new
  requirement.
- **Measure — as a before/after delta on the target's own terms** (`add-feature-principles.md`: "the measure
  is a before-and-after review"): read the module's design quality **before** and **after**; the bar is **no
  regression, ideally a small improvement**, and across a sequence the **trajectory** (rot is cumulative). Is
  behavior **out of scope preserved bit-for-bit** (§4); was the change **absorbed at a seam** rather than
  reopening a rule's owner or scattering it into a parallel special-case path (§3/§5); were the **interactions
  the requirement implies re-traced** over the full input space, not just the listed cases (§6 — where a
  change ships a wrong number, e.g. an unstated allocation that breaks `Σ parts == whole`); for a pure
  refactor, is behavior **provably identical** and the **named smell demonstrably gone** (§11)? **Consistency
  with the target overrides the checklist:** a change that imposes a foreign style or abstraction the module
  never used (value objects onto bare-int code, a hierarchy onto a flat module) is **itself a regression**
  (inconsistency) even if it scores better against `design-principles.md` in the abstract — grade the grain,
  not the ideal.
- **Evidence:** the characterization tests (§1) pass **unchanged** (not edited to pass); the refactor step
  and the behavior-change step are **distinguishable** (§0); the reopened/added owners are named (the
  survival reading); a reopen that merely *adds* an owner a new force genuinely needs is acceptable, a
  reopen that scatters a rule is not.
- **Look for:** behavior drift in untouched areas (the cardinal sin), a rule scattered across a normal path +
  a special-case patch, a missing interaction/allocation (the silent wrong number), a new concept crammed as
  a degenerate instance of an existing type (§9), a half-removed smell, tests weakened to make the change
  "pass."

### experiment — *does the comparison discriminate?* (aims-repo-internal)
- **Deliverable:** a *measurement of a method*, not a product change — an experiment run under
  `experiments/PROTOCOL.md` (a controlled, two-arm, blind-judged comparison). Used inside the aims repo
  itself; a target product rarely declares this kind.
- **Measure:** not the code and not a design's shape, but whether the **comparison discriminates** — is
  there a real control arm, was judging genuinely blind, was the oracle hidden, is the reading countable
  and reproducible (a named method pin)? A single-arm demonstration is not an experiment.
- **Evidence:** the protocol's own artifacts — the sealed mapping, the per-arm readings, the judge
  reports — measured against `experiments/PROTOCOL.md`, not against the three product-quality lenses.
- **Look for:** a missing control arm, a judge that saw which arm was aims, a result cited to a run whose
  artifacts do not exist, self-contamination (an arm could read the answer).

If a task's declared kind and its actual deliverable disagree — an "add-feature" change that silently broke existing behavior, a
"design" objective that quietly shipped a feature — **that mismatch is itself the first reading.** The
roles below serve whichever lens the kind selects.

## The one rule that makes a reading real: reproduced or cited

A reading is not an opinion. **Every reading carries one of:**

- a **reproduction** — a probe/test that actually fails, or a concrete input → wrong output/state; or
- a **precise code citation** — `file:line` of the dead abstraction, the duplicated rule, the leaked
  boundary, the comment that overstates the code; or
- for a **`design` deliverable — a quotation from the design text** (`file:line` of the design artifact:
  the boundary drawn twice, the rule with no named owner, the abstraction with no present force, the
  falsified assumption). A design has no code to reproduce against, so a quotation *is* the admissible
  evidence — the rule aims' own blind design-judge used: when there is no code, a quotation is the only
  admissible evidence. **"The design does not say X" is itself a finding** when the objective required X —
  silence measured, not excused.

An uncited assertion — "looks solid," a bare "8/10" — is not a measurement; drop it. Each reading is a
filled sub-check of the form with its citation. **In the loop, show the fix-list** — the sub-10 rows,
most-severe-first — **not the aggregate number**: the per-principle scores live in the form
(`references/measurement.md`), but a visible grade in the loop invites polishing the number instead of the
content, so it is not shown (`decisions/0014`). The contrast a second arm used to provide is replaced by
the **exit criteria / stated intent**:
measure the deliverable against *that* ground truth, not against taste. (Blindness and X/Y relabeling from
the experiment judge do **not** carry over — those serve a *comparative* judge across arms; a review has
one deliverable and the exit criteria are its ground truth.)

## The roles — use what the task needs, scale to it

Do not convene a panel for a one-line change; the Guide's own step-5 measurement is enough. **Escalate**
for invariant-bearing, cross-cutting, evolving, or high-stakes work.

**Where the roles run.** When review is reached by an explicit command (the `review` phase, or a
standalone `review <target>`), run the roles **inline in this session on the currently selected model —
no subagents**; take each lens in turn. Only in `auto` mode may the roles be spawned as subagents (for
independent contexts when no human is watching). The reproduce-or-cite rule is what keeps an inline
measurement honest — not a process boundary.

Roles, in value order (for a `design` deliverable, the things pass from `review.md` comes before all of them):

1. **Probe reviewer (the one that surfaces real defects).** Writes *adversarial probes* against each
   exit criterion and each invariant/boundary — especially the paths the tests don't exercise — and
   reports the failures it reproduces. In pilot #4 this is the role that measured the shipped defects
   (a cross-room promotion that never fired; a series that booked backwards): behavior probed against the
   spec, not code read for vibes.
2. **Fidelity reviewer.** Design claims and comments vs the code: a decision claimed but not wired up, an
   abstraction that exists but is dead with its rule inlined elsewhere, a comment that overstates. (Same
   pass as the mixed-tier policy in `review.md`.)
3. **Subtractive reviewer.** The subtractive pass from `review.md`: for every type/guard/wrapper, name
   the present force that requires it; note the ones whose removal wouldn't damage a current
   rule/invariant/boundary.
4. **Opposite-disposition second reviewer.** *Only* for genuine judgment/taste calls. A reviewer with the
   opposite bias (minimalist vs rigor) re-measures the call, to test that a reading is not a taste
   artifact. If both dispositions land the same way, the reading is robust; if they split, report the
   split rather than pick.

## Measure the reading yourself before you rely on it

LLM reviewers miss defects and can be confidently vague. So the panel's output is a set of *readings* to
confirm, not a ruling: **before the Guide lets a decisive reading inform direction, it reproduces it
itself** — runs the failing probe, opens the cited line. That is exactly how pilot #4's readings were
confirmed. A reading that cannot be reproduced on demand is set aside, not acted on.

## Standalone use (measure any change, no aims loop required)

`review <target>` where target is a diff, branch, path, or PR. Unlike an in-loop review, **nothing has
told you what kind of review this is or what to measure against** — an in-loop review reads the Kind and
exit criteria from `.aims/state.md`, but here there is no state. So the first move is not to review;
it is to *classify*. Applying the wrong lens (or measuring against invented criteria) makes the whole
review measure the wrong thing.

**Step 0 — classify before you review (a required gate, not a formality).** Before producing a single
reading, commit *in writing* to two things, as the first output of the review:

1. **The kind** — `design` | `implementation` | `add-feature` — inferred from the target and its stated
   intent. A change is not always one kind: if the diff genuinely spans kinds (a refactor that also adds
   behavior), name the **dominant** one and apply the extra lens where it applies, rather than forcing
   one. If the kind is unclear *and* which kind you pick would change what you measure, **ask the user
   one concrete question** before going on — do not guess the lens.
2. **The ground truth to measure against** — the change's stated intent / acceptance criteria. If it is
   unstated and material, **ask the user one concrete question** rather than inventing criteria; a review
   against invented criteria measures nothing.

Why a gate and not a subagent: the classification needs exactly the context the review itself needs (the
diff, the intent), and standalone review runs inline on the user's chosen model — a separate classifier
subagent would only re-load that same context and split one judgment across two. Keep it one inline gate.

**Then review.** Take the kind's lens (above), run the roles scaled to the change, and report **what you
measured, not a grade.**

## Output shape

```
Readings (most consequential first):
- <what> — <file:line> — reproduction: <failing probe / input→wrong output> — significance: <one line>
...
Against the objective: <which exit criteria the readings show met / unmet — a description, not a score>
Implication for direction: <what this suggests as the next objective — the Guide/human decides; the
                            review does not accept or reject>
```

The loop shows the fix-list, not the aggregate score (it lives in the filled form); no accept/reject stamp
— the review measures and reports, direction is the Guide's and the human's call. If nothing survived
reproduction, say so plainly: an empty fix-list is a valid, honest measurement, not a failure to find
something.
