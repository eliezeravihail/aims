# The measurement instrument — one form, everywhere

**All measurement of one design in aims is this one form** — the in-loop review (`SKILL.md` step 5) and the standalone
`/aims-review` fill the same form. A comparison of designs starts with *The object reading* (below), and comes to the form when that does not decide. It does not define correctness; it *reads*
`references/design-principles.md` and turns "does this item hold" into a number. What
differs is only the projection shown (below).

## The structure — chapters are rows, items are sub-checks

`design-principles.md` is chapters (§0–§14), each a list of items. The scoring maps onto that structure
directly:

- **One row per chapter.** The profile is ~15 rows, not one per item.
- **A chapter's sub-checks are its items.** Each item is a binary, cited yes/no against the Step-0
  inventory: holds / does not. **chapter score = round(10 × items-passed / items-applicable).**
- **Applicability prunes hard.** Most items are N/A for a given artifact (architecture/§10 for a
  single-file utility; §14 with no boundary; §11 runtime on a pure design). N/A items leave the
  denominator; a typical review scores 15–25 applicable items across the chapters, not all of them.

## Step 0 — the fixed inventory (before any scoring)

Pin from the spec / the objective's exit criteria, never from the design, and hold fixed for the whole
measurement: **(T)** the things the description is about, each with what it knows and does, listed **before
opening the design** so that the design's own names do not suggest them; **(R)** the rules/invariants, **(X)** the change-axes (+ one plausible unstated variant),
**(C)** the acceptance cases (or, with no numeric cases, the end-to-end capability checks). Every failed
sub-check cites a T/R/X/C item or a named seam.

## Severity — read the class from the source

The tier of a **failed item** follows its **correctness class** in `design-principles.md`:

- a **precondition** item failing (§0's two object rules; all of §1; §5 "one owner"; §0/§5 seam-leak; §11 concurrency-safety under
  concurrency; §14 with a boundary) is **S4** — the code is wrong, not merely less clean;
- a **quality** item failing is **S1–S3** by pervasiveness (cosmetic → local → structural);
- a **conditional** (§13, §14) or **code-leaning** (§12, §11 runtime) item is **N/A** where it does not
  apply.

A chapter's severity is the tier of its worst failed item; that tier sets the chapter's ceiling and weight:

| worst failed item | ceiling | weight |
|---|---|---|
| none | 10 | ×1 |
| S1 cosmetic | 8 | ×1 |
| S2 moderate | 7 | ×2 |
| S3 high | 5 | ×4 |
| S4 severe / correctness | 2 | ×8 |

**§0 (Foundational) carries the heaviest structural weight:** a seam that leaks an implementation, a module
reaching into another's internals, or a missing‑encapsulation failure is S3–S4 and drives the grade down
hard through its weight — never a nit.

## Rules of filling

- **Every item cited** — a pass quotes where it holds; a fail quotes the defect and the T/R/X/C or seam it
  violates. No citation → not counted.
- **One defect, one item** — a defect is scored under the most specific item; other items reference it,
  never re-deduct. With a long list this is what prevents double-counting.
- **Not eyeballed** — the chapter score is computed from its items, never a holistic guess.

## Aggregation

```
grade         = Σ(chapter_score × weight) / Σ(weight)   ← the whole-list weighted score
worst_chapter = min chapter_score
counts        = (#S3, #S4) across items
gate          = any S4 ⇒ BLOCKED (a correctness precondition fails) · else CLEAR
```

**The grade is the weighted list — there is no global cap that overrides it.** A design score grades the
*design*; the weighting already carries severity (a severe chapter takes a low ceiling *and* an ×8 weight,
so one bad chapter pulls the number down hard on its own). A single local, easily-fixed correctness defect
therefore lowers the grade through its chapter — but it never *caps* the whole design to a near-fail, which
would double-count the same defect and let one fixable item bury an otherwise-excellent design.

The **gate** is reported *beside* the grade, not folded into it: `any S4 ⇒ BLOCKED` means "not shippable
until this precondition item is fixed" — a fact about **shippability**, not a verdict that the design is
weak. A design can be strong (high grade) *and* blocked (one S4 to fix); the fix-list projection names
exactly what to fix. Report the grade, `worst_chapter`, the `(#S3,#S4)` counts, and the gate together —
never a bare number, and never a capped one.

**Comparability.** Applicability is decided by Step 0 (the spec), so **all arms of one product share the
same applicable set** and their grades are directly comparable. Grades across *different* products are not
(different applicable sets) — and are never read as a single verdict on the method.

## Two projections — same filled form, shown two ways

- **Building / in-loop (default):** the **fix-list** — only the failed items, sorted most-severe-first,
  each with its citation and the direction to fix it. **No aggregate score shown** — a device so the Worker
  fixes content, not a number (`decisions/0014`), not a principle. The scores exist underneath.
- **Comparing designs (ranking arms):** first the *object reading* (below). When none of its rows separates the designs, the **§0–§14 rubric grade**, scored from the **code** —
  the design's actual structure, never what it says about itself. The weighted-list grade + S-gate (above) is
  the design measure here; a design is good to the degree it holds §0–§14, and nothing else ranks it.
  - **A correctness gate is a floor, not a ranking signal.** Did the arm ship a wrong number on a hidden
    probe? Any fail BLOCKS that arm — but *passing earns nothing*. Tests are behavior, and behavior is
    achievable by any design: a type-switch and a polymorphic engine pass the **identical** suite while
    scoring **16 vs 43** on the rubric (`../../experiments/improve-2026-09/bp14-design-rubric/`). Never let
    test-pass stand in for design quality.
  - **Behavioral facts are weak corroboration, never the lead.** Reopened-owner count and edit locality
    describe what a design *did* under one change; they are **gameable** — a strong model absorbed a change
    with a 3-line seam edit and 0 reopens while leaving a textbook type-switch in place
    (`../../experiments/improve-2026-09/bp13-design-under-surprise/`, part 1). Cite them only to corroborate a
    rubric reading, never to outrank it.

  **The two real risks, handled without leaving the rubric.** The rubric grade can (a) be **captured by
  vocabulary** — a judge sharing the rubric is pulled toward a design that *recites* it — and (b) **ceiling**
  (every arm at the maximum loses resolution). Neither is a reason to demote the rubric; both are fixed inside
  it: (a) score from **code properties** via the disjoint-vocabulary judge below (structure, not
  self-description), and (b) when arms tie at the ceiling, apply the unforeseen change and **re-score the
  design on §0–§14** — a rigid design's §7/§8/§4 scores fall the moment a new variant is added (a type-switch
  must reopen the engine; a polymorphic one adds a class — `bp13-design-under-surprise/part2`) — rather than
  counting edits. This **supersedes** the earlier "lead with the outcome profile" projection
  (`decisions/0019` → `decisions/0021`). It changes only *which reading leads a comparison* — not how a design
  is built, and not the in-loop fix-list.

### The disjoint-vocabulary judge (for a design comparison)

Alongside the two opposite-disposition rubric judges (`../../experiments/PROTOCOL.md` §6), run one
**disjoint-vocabulary judge**: given only the anonymized designs, it scores each **against §0–§14 from the
code** — the observable structure that decides the rubric (type-dispatch vs polymorphism, one owner vs
scattered logic, a rich object vs an anemic data-bag, a seam vs a reopen) — and is **forbidden from crediting
the design's recited language** ("subtractive pass", "concept-fit", "value object"). Because it reads the
code, not the self-description, it cannot be captured by a design that merely recites the checklist — it is
**the rubric measured honestly**, and it is what separated two identical-passing designs **43 vs 16** in
`../../experiments/improve-2026-09/bp14-design-rubric/`. It breaks ties when the two rubric judges split.

## The object reading — comparing designs by §0

It asks what §0 asks: are the objects the real things, are the relations few and downward, does each level speak its own language, does the
work flow through the interfaces. It counts what can be pointed at and gives no grade.

**The fixed list comes first**, written from the problem alone before any design is opened, and it is the same for all of them: the
**things** (T1, T2 …; those that have a state and rules of their own), the **needs** (N1 …; the problem's own numbered items if it has them),
and three walks through the problem from beginning to end, cut into **steps** (S1.1 …), of which some must be refusals, a restart, or
something from outside.

**The reading** is one line per item, `kind name: verdict | evidence`; the evidence is a short quotation or the place.

| line | verdict |
|---|---|
| `thing T1` | `ok`: an object holds its state and does its work. `missing`: it is only an identifier, a record others act on, or a view, or is not there |
| `object NAME`, for every declared one | `thing`; `value`; `outside` (a connection that decides nothing); `property` (only said of another object, but set beside it); `no-thing` (a topic's operations, a rule or a step made into a class) |
| `need N1` | `ok`: an operation or a stated duty serves it. `missing` |
| the level map (§0), without the values | up is counted from the map. `link A → B`, for each sideways one and each skip round an interface that keeps a rule: `needed` with the need in one sentence, `needless`, `bypass` |
| `word Class.operation` | `heard`: its name, parameter or result says what a lower level is made of |
| `step S1.1` | `ok` and which object does it; `no-doer`; `late`: refused later than someone who knew enough could have; `bypass`; `pass-on`: through two or more objects that only hand it on |

When the reader hesitates the verdict is `ok`: a fault is only what can be shown. The reader does not know which design is whose, or what
anyone thought of it. Each design is read **twice, by separate agents** (a cheaper model does), and
`assets/design_reading.py A1 A2 --against B1 B2` adds up and compares.

**The rows are in order, and are not averaged:** things without an object, objects that are no thing, needs not served, links that break
the levels, details heard above their level, steps that go wrong. The first row in which *every* reading of one design is better than *every*
reading of the other decides. A tidy map does not make up for wrong objects: a design of topics' operations has few links and
none upward. When no row separates them, say that; then the form.

**What it cannot see:** whether the names are good, whether an object is too large, whether the fixed list is right. The person who knows
the problem reads the list before the designs are read.

## Building with the same form

The build side runs the same chapters, preconditions first (§0 objects and relations, §1 correctness, §5
one-owner, §0 seams): pin T/R/X/C, make every applicable item hold by construction, and self-fill the form before returning. Never
return a design carrying a failed precondition (S4) or an S3 without surfacing it.
