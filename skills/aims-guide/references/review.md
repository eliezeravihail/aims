# Reviewing Worker results

The Guide **measures** the result against the handoff's exit criteria. A review here informs the next
direction; it is not a gate on the Worker. What the measurement shows feeds the Guide's next-objective
choice — never a verdict that forces compliance.

**There is one measurement instrument: the assessment form** (`references/measurement.md`) — one row per
chapter §0–§14 (its items are the sub-checks), each scored 0–10, every deduction cited. The in-loop review,
`/aims-review`, and any comparison of designs all fill this same form; they differ only in the projection
shown. The things, subtractive and concept-fit passes below are how you fill §0, §7 and §4, and the rules check supplies
findings for §2, §3, §5, §6, §8 and §10–§12 — passes *within* the form, not a separate measurement.

## A design gets one mandatory revise round — measure, return findings, revise

A **`design` objective is never read as met on its first returned pass.** **One** **measure → return the
findings → revise** cycle is mandatory before a design can read `met`. This is the single largest quality
lever the experiments measured, and the evidence is specifically for **one round**: it rescued the worst
checkout arm from an S4 correctness gap (2.0 → 3.5) in a single review-and-revise pass
(`decisions/0011`, `../../experiments/iter-plan/README.md`). Concretely, on a returned design:

1. Measure it — the exit criteria, plus the **things** pass, then the **subtractive** and **concept-fit** passes below.
2. Return the findings — a missing or made-up object, a tangled relation, a leaked boundary, a concept mismatch, an unowned rule, unpaid seam machinery, an
   unproven coverage claim — as the refined direction, and have the Worker revise. Do this **even when the
   first pass already looks good**: the mandated round is what most improves a design that "looks met", so
   it runs regardless. (If the measurement genuinely surfaces nothing substantial, the round is a
   confirming re-read, not busywork — but it is still taken, not skipped.)
3. Re-measure the revision, then read met/unmet.

The mandate is **one** round, not open-ended iteration — that is what you asked for and what the evidence
covers. If that one round still leaves a substantial finding, the ordinary loop continues toward the
objective exactly as it always could (`SKILL.md` step 6); nothing here forces convergence.

This stays **direct-and-measure, not a gate**: the findings are the next direction and the Worker revises —
the same move the loop already makes for an unmet objective. What is mandatory is only that the Guide may
not declare a design `met` without having taken the one revise round; the review still reports and informs,
it does not stamp accept/reject or police the Worker (`SKILL.md`, "Direct and measure — do not coerce"). It
applies to `design` objectives (including the opening panel-plan round's merged result); `implementation`
and `add-feature` objectives keep their single correctness/behavior-preservation measurement — a revise
round there only re-runs passing checks.

## How the review is presented — the build-time projection

Fill the form (`references/measurement.md`), then show the **building projection**: only the rows **below
10**, sorted **most-severe-first**, each its principle + citation + the direction to fix it. **Do not show
the aggregate score.** A design carrying a correctness or ownership fault (§1/§5) heads the list; cosmetic
nits trail it.

Not showing the score in the loop is a **practical device, not a principle** (`decisions/0014`): during
construction the Worker should fix *content*, and a visible number invites polishing the number instead.
The scores still exist underneath — they are simply not what the loop displays. The full scored profile is
shown only when the point is to *compare* designs (ranking arms, tracking a design across revisions).

## Review order

1. Re-read the objective and exit criteria before reading the Worker's suggested follow-up.
2. Check evidence for each material criterion.
3. Distinguish implementation completion from objective completion.
4. Treat newly discovered facts as inputs to objective selection, not automatic TODO additions.
5. Preserve counterevidence: a design cost may be justified.
6. When the work replaces an existing design, check it against the list of what that design could do and what
   it protected (`references/discovery.md`, "Entering an existing codebase"). Anything lost without the
   owner's decision is a finding.

## Completion rules

Mark a Guide TODO complete only when the underlying outcome is demonstrated.

Examples:

- "Added interface" is not evidence that the intended change or responsibility is localized.
- "Tests pass" is useful but does not prove a boundary unless the tests exercise that boundary.
- "Tests pass" also does not show the suite protects against regression — check that non-trivial
  decisions the diff touches are covered even where they already looked correct, not only the new
  edge cases, and that no test merely restates an assignment, a getter, or a language guarantee.
- "No cycle detected" does not prove responsibilities are coherent.
- A small duplication can be acceptable evidence of deliberate independence rather than a defect.

## The things pass — is it built from the right objects? (run this first, on every returned design)

It comes first because the other passes take the design's objects as given. A design made of the wrong
objects can own every rule once, have clean layers, and pass both of them. It also reads well, so a general
"is this good?" tends to praise it. Do the steps in order and write each answer down
(`design-principles.md` §0 defines what counts):

1. **Before opening the design**, list the central things from the problem's description alone (T in
   `measurement.md`): what each is, knows and does.
2. **Each thing on the list: where is it?** Name the object that holds its state and does its work. "Only an
   id", "only a record" or "only a view" is a **missing thing**.
3. **Each object in the design: what is it?** Finish "it is a …" in one sentence without code words, and point
   to the thing on the list, or to the outside system or caller it connects. If the honest sentence is "it
   handles / manages / checks …", it is **no thing**. If it is "the … of" another object and nothing more, it is a
   property of that one, listed as an object by mistake.
4. **Make the level map** (`design-principles.md` §0) yourself, from the declarations, and only then compare it with the
   designer's: a link missing from theirs, or given another direction, is a finding. A design's own statement that nothing
   points up is not evidence. For each violation say which of the two causes it has, the objects used wrongly or the levels
   designed wrongly; the second goes back as a change of the objects, not of the link. Say each link as a sentence about
   the problem. Every link up, every sideways link that the object above could have made unnecessary, every link
   with no sentence, and every stop that only passes the call on is a **tangled relation**. Give the three
   counts even when nothing is wrong; a reviewer who does not count links does not notice the tangle.
5. **Write each level's vocabulary**, from the names, parameters and results of its operations. A word that
   belongs to a level below is **detail heard above its level**; a level with no word of its own **adds nothing**.
6. **Walk one scenario from start to end.** At every step name the object that does it and the object that
   may refuse it, and mark whether the step goes through a level's interface or moves between peers inside one. A
   step around an interface, or a run of steps from peer to peer, is a **tangled relation**. A step nobody does, or a refusal that comes later than it could, is a finding, and usually
   points at the thing that is missing.

Report counts, each with its citation: missing things, objects that are no thing, tangled relations, details
heard above their level, steps with no doer. If most objects fail, do not send back a list of repairs. The direction is to start again from the
list of things, because splitting, merging or layering the wrong objects leaves them wrong.

## The rules check — are the accepted rules kept?

After the things pass, run the checkers of `references/rules-check.md`: objects and levels, architecture, code smells
and security on a design, and clean code as well on code. Each works from a file of accepted rules with its sources, on a cheap model. Verify every
finding before it reaches the fix-list. If the things pass says to start again from the list of things, skip this check: it
would polish objects that are about to go.

## The subtractive pass (run this on every returned design)

A design objective reliably produces a domain that is sound at the core and **over-built at the
seams**: value objects that own no rule, guards against callers that don't exist, a "tell-don't-ask"
method that nothing calls, an abstraction placed for a future with no present force. The additive
instinct ("what type would model this cleanly?") does not catch these; you need an explicit
*subtractive* pass — run it on every returned design before its readings inform the next direction. (This
is a required *pass*, not a gate: like the rest of the review it measures and reports; it never stamps a
design accepted or rejected — see `references/review-panel.md`.)

For **every** type, interface, guard, wrapper, or abstraction the Worker introduced, ask one question:

> **What present product force requires this to exist?** If I deleted it, would the ownership of a
> current rule, invariant, or boundary actually be damaged?

- If deleting it damages a real, current ownership — it earns its place. Keep it.
- If deleting it only costs "it's tidier" / "it's more consistent" / "a future change might want it"
  — it is ceremony. Record it as a reading: the next direction is to remove or collapse it.

This is a counter-architecture critique, not a line-count rule. A 25-line class holding four fields
with no behavior, a `Symbol`-guarded constructor on a single-author page, a two-value enum that is a
boolean with a label, an accessor no production path calls — each *reads* as discipline and is in
fact rent paid to nobody. The test is not "is it clean?" but "does its removal break the ownership of
something the product needs today?" Prefer a little duplication to an abstraction that fails this test
(Metz). Apply it hardest to the *edges* — the domain core usually earns its types; the seams are
where the unpaid machinery collects.

A capability the usage scenario requires a user to have — an affordance the product's stated
requirements include — is not machinery this pass cuts: it has a present force (the requirement) and
earns its place. This pass removes *unforced* machinery; making sure the needed affordances are stated
requirements in the first place is discovery's job (see `references/discovery.md`, "Every action implies
its complement"), not a judgment to reconstruct here from the built design.

## The concept-fit pass — is each element the kind of thing it *is*? (run on the design, before code)

Where the subtractive pass asks *should this exist*, this pass asks *is this the right shape for what it
is*. It catches the failure `design-principles.md` §4 names as the **value-correct cram**: an element that
is arithmetically or behaviourally correct while modelled as a degenerate case of a concept it does not
share — the axis-aligned rectangle stored as an `OrientedBox` with `angle = 0`, correct in every number
and wrong in kind.

For **every** element in the design, ask:

> **Is this the kind of thing it is, or a different kind forced into this shape?** In particular: is a
> *decomposition* (a whole partitioned into its parts) being modelled as a *movement* (a step that changes
> a running value), or the reverse? A movement carries a **delta**; a decomposition carries **shares of a
> total**. Forcing one into the other's structure always leaves a tell — an inert member present only to
> make the wrong shape fit: a zero delta, a field that is `None` for every case but one, an entry that
> moves nothing and only restates a number computed elsewhere.

The same failure recurs whenever **any** concept is forced into a neighbouring one, and the tell is always
an inert stand-in. Watch for: a distinct concept modelled as a synthetic instance of an adjacent **entity**
(a cleanup buffer as a `Booking` with no booker); a first-class **effect** modelled as the *absence* of
another (an explicit `deny` as a missing `allow` — which then cannot outrank an allow); a **filter** or
**sequence** rule modelled as a **score** (a blocked item as a `-inf` weight, a "no 3 in a row" rule as a
penalty — neither of which actually guarantees the rule). Each is correct by value on today's cases and
wrong by concept, so it survives review and breaks on the change that leans on the concept it got wrong.

The reason this pass is needed at all: such an element is **correct by value and wrong by concept**. The
numbers come out right, so no test fails and no case breaks — which is exactly why it survives an ordinary
review, and why it is not caught by asking "is this clean?" It is caught only by asking "is this what it
claims to be?" When you find one, the fix is to model the concept by its own nature — the decomposition
*beside* the movement chain, joined at a single shared number, never inside it — and the tell disappears
because the shape now matches the thing.

**Run this on the design, before a line of the body is written** — this is the pass that most rewards
being early. A concept mismatch is legible in the design's own prose (a type's fields, a seam's contract,
an ordered list that quietly contains a non-move); buying it out there costs an edit. The same mismatch
found after implementation costs a rewrite of everything built on the wrong shape, and — because it is
value-correct — it is usually a *latent, architectural* fault: it passes every test today and only forces
the rewrite when a later change leans on the concept it got wrong. Catching it in the design is the whole
point of reviewing the design.

## Mixed-tier execution: a strong review after a cheap implementation

aims already splits *direction* (the Guide) from *execution* (the Worker); that split maps cleanly
onto model cost. Running the Worker on a cheaper model and keeping the review strong is usually
cheaper than running a strong model on the whole task — implementation is the token-heavy phase, a
focused review is not — while still catching what a weaker executor drops. So when the Worker ran on
a cheaper model, do not treat "tests pass" as done: run an explicit **design-fidelity review** (ideally
with a stronger model) that reads the implementation against the design and hunts the specific gaps a
weaker executor leaves:

- a binding design decision that was *claimed in a comment but not wired up* in the code;
- an abstraction the design asked for that exists but is **dead** (nothing in production calls it),
  with the rule it was meant to own quietly inlined elsewhere;
- a boundary the design drew that the code leaks across;
- a distinct concept the design would model as a first-class type left as an **anemic data-bag** while a
  type-code switch (`isinstance` / a kind tag) in a central function owns all of its logic — the
  OCP-reopen that the design's one-owner rule was meant to prevent. This is a *structural* gap, not a
  correctness bug: the build usually passes its tests, so "tests pass" will not surface it — only reading
  the implementation against the design does.

Fix each by making the design's intent real (route the caller through the owner), not by deleting the
intent — unless the subtractive pass says the abstraction should not exist at all. This holds only
while the review stays a *review*: if it turns into re-implementation or many rework rounds, the cost
advantage is gone and a stronger executor was the right call. (Observed directly: a Sonnet Worker
built a difficulty type exactly as designed but left its predicate dead and inlined the rule in the
generator; a strong fidelity review caught and repaired precisely that, at review cost. Observed again
under measurement: on a rule-engine card a cheaper Worker centralized all rule logic in an `isinstance`
type-switch over anemic rule classes on roughly one build in three; a strong review flagged that
structural gap on **every** such build and named the polymorphic seam — the same gap a design principle
*injected into the Worker's prompt* did not prevent on that tier, which is why the review, not the
advice, is the load-bearing step when the Worker is cheap.)

## When the measurement shows the objective not yet reached

These are readings that the objective has not been reached — the Guide takes them as input to the next
direction (continue toward the objective), not as a verdict against the Worker. The measurement shows the
objective unmet when the Worker:
- optimized a proxy metric instead of the stated objective;
- expanded scope without evidence that expansion was necessary;
- created abstractions not tied to a current force;
- changed preserved behavior;
- claims success without observable evidence;
- diverges from a principle in `references/design-principles.md` in a way that matters for this
  objective (cite which one and why — these are understanding checks, use them the same way).
- models a concept as a kind of thing it is not — a decomposition as a movement, or the reverse — carried
  by an inert member (a zero delta, an always-`None` field) that is correct by value and wrong by concept
  (the concept-fit pass above; this is `design-principles.md` §4's value-correct cram, and it is a latent
  architectural fault, so it is worth a direction even when every number is right).
