# Design principles

The single, professional checklist that defines **what correct code and architecture mean** — used both
to build and to grade. Comprehension checks, not code metrics: none is computed from a line count or a
tool. Organized by topic; each item is one checkable principle.

**This document is the single source of correctness.** Everything else in the method is a *tool* that
*reads* it — the build instructions, the measurement (`references/measurement.md`), the fix-list, the code
review — none defines correctness on its own. (aims rests on one assumption: a model optimizes the goal it
is given, not the instructions it is handed; so if you want correct code you make correctness the goal, and
this list is what "correct" means. See `SKILL.md`.)

**How it is used.** Building: make each item hold by construction. Grading: score each item as a binary,
cited sub-check; `measurement.md` turns the results into a number. The scoring reads each item's
**correctness class** from here — it does not redefine it:

- **Preconditions** (a violation makes the code *wrong*, not merely less clean, and caps the result
  hardest): §0's two object rules (the objects are the problem's things, their relations are the problem's
  relations); all of §1; §5's one-owner-per-rule and the module-seam rules of §0 and §5; §11
  concurrency-safety under real concurrency; §14 where a trust boundary exists.
- **Conditional** (scored only where the product states the need): §13 (performance), §14 (security).
- **Code-leaning** (N/A on a pure design document): §12 (testability), the runtime items of §11.
- **Quality** (a violation lowers quality by its pervasiveness): everything else.

**What it guards hardest against:** the dominant failure of unguided generation is *too little structure* —
flat code, inline literals, primitive obsession, anemic bags, unowned rules, modules reaching into each
other. Over-engineering is a lighter, secondary fault. When unsure, the graver risk is too little structure.
A design can also have plenty of structure and be built **from the wrong objects**: tidy layers, one owner per
rule, and nothing in it that the problem is about. That is not over-engineering and more structure does not
cure it; the first two items of §0 are about exactly this.

---

## 0. Foundational principles (they dominate the rest)

- **The objects are the things the problem is about** *(precondition)*. List the things in the problem's own
  description: what each one is, what it knows, what it does. Those are the objects. Each central thing is an
  object that holds its state and does its own work, and each object can be said in one plain sentence, "it is
  a …", to someone who knows the problem and not the code.
  - **Missing thing:** the description keeps talking about it, but in the design it is only an identifier, a
    record others act on, or a view.
  - **Object that is no thing:** a topic's list of operations (`OrderOperations`, `BookingManager`), a rule given a
    class of its own, a layer's pass-through, or a bag of "everything as it is now" handed to whoever decides.
    Renaming it to a noun changes nothing: judge by what it holds and does, not by its name.
  - **A property is not a thing.** What is only said *of* something, and has no life apart from it, is an attribute of
    that thing: a project's status light, an order's total. Its type may be a small value, but it does not appear beside
    its holder among the objects, and the holder works it out.
  - **What may exist without being a thing of the problem:** the connection to something outside (storage, a
    vendor, a screen) and the entrance that serves an outside caller, as long as neither decides anything; a
    value; and an activity that truly belongs to no single thing, when the design says why none can own it.
  - A program about a computation has things too: a document, a token, a schedule. A small function that
    transforms one of them needs no class around it.
- **The relations are the problem's relations, and they are few** *(precondition)*. Each link between two objects
  is a sentence that is true of the things themselves ("a payment settles one invoice"). An object
  knows as little as it can, and the whole can be drawn and followed without a legend.
  - **Down: the normal link.** The objects stand in levels, the whole above its parts (an order above its lines), and
    an object does its work by using what is directly below it.
  - **Sideways: only when it cannot be done otherwise.** Two objects of one level usually do not know each other; what
    involves both is done by the one above that holds both. Each sideways link states why that is not possible.
  - **Up: never.** An object does not know who holds or uses it, by type, by identifier or by a call. If something
    above must hear of a change, the object returns it or announces it without knowing who listens.
  - **Work flows through the levels' interfaces.** Each level offers the one above it an interface, and that is the
    only way in: nobody reaches past it to an object inside, or skips it to a level further down. A piece of work
    goes down through the interfaces and its result comes back the same way, with as few steps as possible between
    objects inside a level. A long path from peer to peer means the level above is not doing its part.
  - Levels are levels **of real things**. Layers of operations that all call downwards keep this rule and fail the
    first one.
  - **Tangled:** a link upwards; a sideways link with no stated need; a call that goes around a
    level's interface; two objects that call each other; a link no sentence about the problem explains; one step that
    crosses several objects which only pass it on; one object that everything goes through; a step that happens
    "afterwards" with no object doing it.
  - **Hiding links is not removing them.** Moving them into a layer or a coordinator that knows everybody makes
    the drawing tidy and the relations worse. When the links are tangled, suspect the objects first.
- **Each level speaks its own language.** A level has one vocabulary: the things it holds and what is said about
  them there. At the level of a house one speaks of doors and windows; the colour of the aluminium and the grain of
  the wood belong to the door and the window, and are not heard above them. Names, parameters, return values and
  errors all keep to it.
  - **Detail heard above its level:** an operation, a parameter or a result that names what a lower level is made of
    (a house asked for its frame's alloy; a project that speaks of terminal keystrokes).
  - **Mixed level:** one interface where some operations speak of the whole and others of a part's inside.
  - **Level that adds nothing:** it repeats the words of the level below. Either it has something of its own to say,
    or it should not be there.
  - A detail someone above must decide goes down in that level's words ("a door for a wet room"), and the level below
    turns it into its own.
- **The level map: set the objects out in levels, and the violations show.** A working tool of whoever designs or reviews,
  written as text; nobody has to draw it or show it to the owner. Make it before the design is handed over, and again after
  every change of an object or a link.
  1. **Levels.** Number them from the top, one line each: what this level speaks of, then its objects. The whole stands
     above its parts. A thing with a life of its own that others refer to, and that knows none of them (a product that order
     lines name), stands below them all. If it does know one of them, it cannot stand there, and one of the two links has to
     go. Every object has one place, given by this and never chosen to make a link come out right. Two lines have no number.
     `outside`: what is not part of the system, with the interfaces the system reaches it through. `shared`: the plain words
     every level uses, which are values or fixed facts that hold no rule about the others and know none of them
     (an amount, a date, a city). An object with a life of its own is never shared, and neither is its identifier.
  2. **Links.** Go object by object through the declarations, not through memory or through what the text claims about
     itself. A field, a parameter, a result, a call, a created object and a *stored identifier* of another object are all
     links. Write each as `from (level) → to (level)`, with the declaration it was read from.
  3. **Direction, from the numbers alone.** To a higher number: down. The same number: sideways. To a lower number: up.
     More than one level down: a skip. A link with `outside` is counted apart, and a link to a shared word is not listed.
     No argument changes a direction; an argument only says why a link stays.
  4. **Read the result.** Up: a violation. Sideways: a violation unless the need can be said in one sentence. Skip: fine
     unless it goes around an interface that keeps a rule. A level with nothing to say of its own, an object that fits on
     no level or on two, an object that nearly every link touches: suspect the object, not the link.
  5. **Each violation has one of two causes. Find which before repairing.** Say what the link is needed for, in the
     problem's words, and ask whether the need is real.
     - **The objects are used wrongly.** The need is not real, or the levels already serve it: the object above can do the work, pass
       the fact down or take the result back. Repair the use; the objects stay. (A payment holds its order in order to refuse too
       large a sum. The order knows what is still owed and can refuse by itself.)
     - **The levels are designed wrongly.** The need is real and the present objects cannot meet it without the violation. Then the
       link is right and the design is not: change the objects. One stands on the wrong level, two are really one, one is really two, or
       a thing is missing. (One payment settles several orders and has to name them. It was never inside an order: it
       stands above, and holds what it paid on each.)

     The sign of the second cause: remove the link and the need comes back elsewhere, as a second copy of the fact, a parameter handed
     through objects that do not use it, or a coordinator that knows both. Do not hide a real need in this way, and do
     not excuse the link because it is needed. After either repair, make the map again.

  ```
  1 the shop            Shop
  2 one order           Order
  3 inside an order     Line, Payment, Refund
  4 what is sold        Product
  outside               Bank
  shared                Money, City

  Shop (1) → Order (2)          orders: list[Order]        down
  Order (2) → Line (3)          lines: list[Line]          down
  Order (2) → Payment (3)       payments: list[Payment]    down
  Order (2) → Refund (3)        refunds: list[Refund]      down
  Line (3) → Product (4)        product: ProductId         down
  Refund (3) → Payment (3)      payment: PaymentId         sideways: a refund gives back one payment
  Payment (3) → Order (2)       order: OrderId             UP: the order can refuse by itself; drop the field
  Payment (3) → Bank (outside)  bank: Bank                 outside
  ```

  `python3 <this skill's folder>/assets/level_map.py MAP` reads a map in this form (two or more spaces before a level's objects),
  works the directions out again and names what is not simply down, and every object left without a place or a link. It cannot
  see a link that was not written. Run it on the map, and fix what it says about the map itself first.
- **Encapsulation behind an exposed interface — the primary discipline.** A module exposes an interface
  outward and hides its internals, so it is maintained and changed independently without breaking its
  callers. Build in **small, well-bounded parts** — what keeps a design tractable to write, review, and
  (critically for an LLM) generate correctly.
- **Across a module seam, speak only published types — never a concrete implementation.** Between large
  modules (e.g. a dataset → a model → a measurer) exchange a shared foundational object, or the *other
  module's published, generic type* (e.g. `OrientedDataset`) — never a specific implementation of it
  (e.g. `CvOrientedDataset`). A module never references a class living inside another module.
- **Inside a module, build on foundational value objects.** Small foundational types (e.g. `OrientedBox`,
  `Point`) are the working currency between a module's own classes.
- **Where foundational objects come from.** Either defined up front as part of the interfaces, or taken from
  foundational libraries that will never be replaced (e.g. a numpy tensor — a dependency fixed before the
  design). Both may cross seams.
- **When in doubt, add an interface, don't omit it.** A missing seam later forces exposing an implementation
  or a breaking internal change; a spare seam is a light, local cost. (When this collides with YAGNI on the
  same element, the tie-break in §7 decides it by the change-axes — not by taste.)

## 1. Correctness & contracts *(precondition)*

- **Functional correctness** — produces the required result for every specified case and every interaction
  they imply (a change-axis crossed with a rule).
- **Contracts** — each operation states its preconditions, postconditions, and invariants; the invariant
  holds before and after.
- **Edge & boundary coverage** — empty/one/many, zero/negative/overflow, ordering, duplicates, the absent
  optional, time.
- **Fail fast** — reject an invalid state at the boundary, at once, with a clear error; never propagate a
  bad value.
- **Defensive at the edge, trusting inside** — validate untrusted input once at the boundary; the core
  assumes valid inputs.
- **Trace the full input space (the procedure, not just the cases)** — verify every acceptance case, and
  for each change-axis (X) crossed with each rule (R) the interaction it *implies*, over the whole input
  space — not only the listed cases. This is the step that surfaces a required output no stated case
  exercises; skipping it is how a clean design ships a wrong number.

## 2. Functions & control flow

- **Do one thing** — a function has a single, well-defined job.
- **Single level of abstraction (SLAP)** — a function mixes only one altitude; high-level steps don't sit
  beside low-level detail. (§0 asks the same of whole levels of objects.)
- **Command–Query Separation** — a function either changes state or returns a value, not both.
- **Few parameters, no flag arguments** — long lists and boolean flags signal a function doing too much.
- **Guard clauses over deep nesting** — return early; keep nesting and cyclomatic complexity low.
- **No surprising side effects** — an effect the name doesn't imply is a defect.

## 3. Naming, comments & readability

- **Intention-revealing names** — the name says what it is/does; searchable, pronounceable.
- **One word per concept** — consistent vocabulary; no synonyms, noise words, or encodings.
- **Comments say *why*, not *what*** — explain intent/trade-off the code can't; delete redundant or
  commented-out code.
- **Comments stay true** — a comment that contradicts the code is worse than none.
- **Failure speaks the consumer's concept** — an error message says what happened and what to do, in the
  reader's terms, not an internal variable or a raw exception.

## 4. Types & domain modeling

- **Value objects over primitives** — a concept with rules/identity gets its own type, not a bare
  string/int.
- **Rich domain model** — objects own their behavior and enforce their rules; not data bags with logic in
  "managers." Tell-Don't-Ask: tell an object what to do, don't pull its state and decide outside it.
- **Make illegal states unrepresentable** — model with sum types/enums so invalid combinations can't be
  built.
- **Concept fit** — model a thing as the kind it *is*, not as a degenerate or synthetic instance of a
  neighbouring type. The cram is value-correct and concept-wrong, so it passes every test and only breaks
  under a later change; its tell is always an inert stand-in. It recurs in several shapes: a decomposition
  forced into a movement (tax as an `Adjustment(delta=0)`), a distinct concept forced into a neighbouring
  entity (a cleanup buffer as a synthetic `Booking`), a first-class effect modelled as the *absence* of
  another (an explicit `deny` as a missing `allow`), a filter or sequence rule modelled as a score (a
  blocked item as a `-inf` weight).
- **One abstraction level per family** — peers share a conceptual altitude (LSP); no member that is really
  an implementation detail.
- **Immutability by default** — prefer immutable values; mutation is the justified, localized exception.

## 5. Encapsulation & information hiding

- **Program to an interface** — expose an owned abstraction (a domain type), never a concrete
  implementation type.
- **Calibrate the interface** — the crossing type is the most generic still complete for the consumer and
  producible by every implementation (floor = consumer's need, ceiling = weakest producer).
- **Information hiding** — expose the least; hide representation and decisions likely to change.
- **Law of Demeter** — talk to immediate collaborators; don't reach through object chains.
- **Errors are boundary vocabulary** — at a public seam, translate an implementation exception into the
  module's own error type; define one error type per distinct handling (no dead subtype nobody catches);
  let an unactionable, process-fatal failure fall rather than wrap it.
- **One owner per rule** *(precondition)* — each stated rule has one home and one path all callers use. A
  design intent, not a language-enforced guard (a dynamic language can always be tricked; the point is that
  the intended paths funnel through one place). When a rule **gains a case under a change**, absorb the new
  case in that one owner; a parallel "special-case" path bolted on beside the normal one silently creates a
  second owner (a cleanup buffer enforced once inside the occupancy model — not again as a separate trailing
  filter). **The owner is the thing the rule is about** (§0), never an object made up to hold the rule: "a
  shipped order cannot be cancelled" is the order's to enforce, not a `CancellationPolicy`'s.

## 6. Coupling, cohesion & dependencies

- **High cohesion** — a module's parts serve one purpose.
- **Low coupling** — minimize what one module must know of another; prefer the weakest coupling that works.
- **Single Responsibility** — one responsibility / one reason to exist; avoid the God class.
- **Interface Segregation** — no client depends on methods it doesn't use.
- **Dependency Inversion** — depend on abstractions; policy doesn't depend on detail.
- **Acyclic & stable dependencies** — no cycles; dependencies point toward the more stable, more abstract
  side.
- **Connascence** — prefer weaker forms (name > position > meaning); keep any strong connascence local.

## 7. Change & extensibility

- **Open/Closed** — a foreseen change extends at an existing seam, not by reopening an owner.
- **Localize change axes** — what changes together lives together; what changes for different reasons/rates
  lives apart.
- **DRY as knowledge** — one authoritative home per fact — yet duplication is cheaper than the wrong
  abstraction (Metz).
- **YAGNI** — build for present forces; no speculative generality. Size is a forcing question, not a line
  limit.
- **Subtractive discipline** — every type/layer/abstraction answers to a present force; cut what pays for
  nothing.
- **Schema/representation evolution has one owner** — a change to a persisted or exposed data shape (a
  record's fields, a wire/DB schema, an explanation chain) is absorbed at one place, not threaded through
  its consumers. The reopen usually lands exactly here; §6/§9 cover only half of it.
- **Structure vs YAGNI — the tie-break.** When "add a seam" (§0/§5) and "cut what pays for nothing"
  (YAGNI / the subtractive item above) disagree on the *same* element, resolve by the change-axes (X): a
  seam no X-item would ever use
  is over-build — a §7 finding, **at most S1** (a light, local cost); a seam a foreseeable X-item would
  force open is under-provision — a §6/OCP finding at **S3**. **Falsifier:** name the X-item the seam
  serves — none → over-built; one → omitting it is the fault. (This asymmetry is the registered decision
  rule, so the structure-vs-minimalism call is not left to a judge's taste.)

## 8. Code smells (Fowler's catalogue)

Each smell with its sign, its exceptions and its fix: `references/rules-code-smells.md`. The same for architecture and for
clean code: `references/rules-clean-architecture.md`, `references/rules-clean-code.md`. For objects and levels of
abstraction, and for security: `references/rules-objects.md`, `references/rules-security.md`.

- **Bloaters** — long method, large class, long parameter list, primitive obsession, data clumps.
- **Change-preventers** — divergent change, shotgun surgery, parallel inheritance.
- **OO-abusers** — type-code/switch instead of polymorphism, refused bequest, temporary field, alternative
  classes with different interfaces.
- **Couplers** — feature envy, inappropriate intimacy, message chains, middle man.
- **Dispensables** — duplicated code, dead code, lazy class, data class, speculative generality, comments
  compensating for bad code.

## 9. Design patterns (by force, not fashion)

- **Choose by the force** — a pattern is a named solution to a recurring problem; apply it when that force
  is present, not for sophistication.
- **Composition over inheritance** — prefer delegation; inheritance only for genuine subtyping (LSP).
- **Know the common ones** — Strategy, Factory / Abstract Factory, Adapter, Decorator, Observer, Template
  Method, State, Command, Composite, Repository.
- **Avoid pattern abuse** — indirection with no present force is a smell, not a merit.

## 10. Architecture & separation of concerns

- **Layered separation** — presentation, domain, and data are distinct; each depends only inward.
- **UI/domain separation** — MVC / MVVM: the domain never depends on the view.
- **Ports & Adapters (Hexagonal / Clean Architecture)** — the domain is independent of I/O, frameworks, and
  databases, reached through interfaces.
- **Component principles** — cohesion (REP/CCP/CRP) and coupling (ADP/SDP/SAP) govern how modules group and
  depend.
- **Boundaries on real change axes** — draw a seam where variation is foreseeable, not by default.

## 11. State, side effects & concurrency

- **Minimize mutable & shared state** — less shared mutable state, less action-at-a-distance.
- **Functional core, imperative shell** — pure logic at the center; side effects at thin edges (humble
  object).
- **Idempotency** — a retryable operation applied twice equals once.
- **No global mutable state** — global data is where order-dependence and races live.
- **Concurrency safety** *(precondition under real concurrency)* — shared state under concurrent access is
  synchronized or confined; no data race.

## 12. Testability & tests *(code-leaning)*

- **Verifiable by construction** — non-trivial decisions reachable by fast, isolated tests; dependencies
  injected, edges seam-able.
- **Test behavior, not implementation** — assert the observable contract, so a refactor doesn't break the
  tests.
- **FIRST & the pyramid** — fast, isolated, repeatable, self-validating, timely; many unit, fewer
  integration, few end-to-end.
- **Cover every non-trivial decision** — including paths that already look correct (regression guard), never
  a coverage percentage.

## 13. Performance & resources *(conditional — scored only against a stated requirement)*

- **Against stated requirements** — complexity, allocations, and I/O fit the declared need; no accidental
  quadratic or reload-in-a-loop.
- **Measure before optimizing** — optimize the proven hot path, not a guess.
- **Never a proxy for quality** — fast isn't thereby well-designed; slow isn't thereby badly designed.

## 14. Security & trust boundaries *(conditional — scored only where a boundary exists)*

- **Validate & encode at the boundary** — untrusted input validated in, output encoded out.
- **Least privilege & secure defaults** — each component runs with the minimum it needs; safe by default.
- **Own secrets & authorization at one boundary** — not scattered; follow established secure-coding practice
  (OWASP).

---

*Sources: Clean Code and Code Complete (function-level clean code, naming, comments); The Pragmatic
Programmer (DRY, orthogonality, Law of Demeter); Refactoring — Fowler (the smell catalogue, anemic model,
primitive obsession); Design Patterns — GoF (pattern selection, composition over inheritance); SOLID and
Clean Architecture — Martin (SRP/OCP/LSP/ISP/DIP, the component principles, layering, ports & adapters);
Domain-Driven Design — Evans (the model speaks the problem's language, value objects, published language / shared kernel); Design by Contract —
Meyer; ISO/IEC 25010 (functional correctness, performance, security as separate qualities); OWASP (secure
coding).*
