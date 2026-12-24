# Code smells: rules for review

These rules cover signs of decay in how responsibility, data and knowledge are spread over classes, modules and functions: too much in one class, the same knowledge kept twice, repeated choices on type, missing types, loose state, coupling, and structure nobody needs. A smell is a sign that calls for a look, so report a violation only when the evidence named in the rule can be quoted, and drop it when a listed exception fits.

Neighbours. The O rules (`rules-objects.md`) own how one object is built and used: behaviour kept away from its data, type tests, open or shared data, private access, substitution, pass-through levels, and interfaces with one implementation. The A rules (`rules-clean-architecture.md`) own modules, layers and aggregates. The C rules (`rules-clean-code.md`) own function bodies, names, errors, comments and tests. If you hold both files and a rule here and an O rule fit the same fault, report the O rule only, unless it names another owner.

The numbers S1, S2, S11, S25, S28 and S29 are retired and are not used again.

## A. Too much in one place

### S3 Large Class (God Class, Blob)
**Rule.** Split a class that centralises unrelated work or runs other classes by handling their data.
**Violation.** Methods fall into two or more groups that share no fields, or one class makes most decisions while its collaborators only hold data. Name the groups or the collaborators. Size supports the case. Default limits differ: public methods over 20 (Pylint), methods over 35 (SonarJava), fields over 15 (PMD) or 20 (SonarJava). PMD's God Class, after Lanza and Marinescu, needs all three of: total complexity of 47 or more, more than 5 foreign attributes used, and under one third of method pairs sharing a field.
**Not a violation.** Size alone. A facade that only delegates. A broad but cohesive type, such as a collection or matrix. Generated code, parsers and test classes. A class that wires the application together.
**Fix.** Extract Class, one per group; Replace Type Code with Subclasses; Move Function to the data holders.
**Example.**
```text
# bad
class Library: add_book, find_book, charge_fine, refund_fine, send_reminder, print_card
# good
class Catalogue: add_book, find_book
class FineAccount: charge, refund
class Reminders: send
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Large Class](https://github.com/Luzkan/smells/blob/main/content/smells/large-class.md); PMD, [GodClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/GodClassRule.java); Pylint, [design checker](https://github.com/pylint-dev/pylint/blob/main/pylint/checkers/design_analysis.py); SonarJava, [S1448](https://github.com/SonarSource/sonar-java/blob/master/java-checks/src/main/java/org/sonar/java/checks/TooManyMethodsCheck.java) and [S1820](https://github.com/SonarSource/sonar-java/blob/master/java-checks/src/main/java/org/sonar/java/checks/ClassFieldCountCheck.java).

### S4 Divergent Change
**Rule.** Give a class or module one kind of reason to change.
**Violation.** One unit holds decisions that would change for unrelated causes, such as a price formula, a storage format and the wording of an e-mail. Name at least two causes and the member each would touch. In a design: a responsibility statement that joins unrelated jobs. If S3 also fits, report once, under the rule with the better evidence.
**Not a violation.** A coordinator that calls each concern in turn and holds none of the detail. Several operations that all serve one rule or concept. Causes that can only be imagined, with no matching member on the page.
**Fix.** Extract Class; Split Phase; Move Function.
**Example.**
```python
# bad
class Invoice:
    def total(self): ...          # changes with tax rules
    def to_sql(self): ...         # changes with the schema
    def reminder_text(self): ...  # changes with marketing
# good: Invoice.total, InvoiceStore.save, ReminderLetter.text
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Divergent Change](https://github.com/Luzkan/smells/blob/main/content/smells/divergent-change.md), citing Mäntylä and Wake.

## B. The same knowledge in more than one place

### S5 Duplicated Code
**Rule.** Keep one copy of a piece of logic.
**Violation.** Two or more blocks do the same thing with the same structure, allowing for renamed variables. Quote both. Tool limits: 4 similar lines across files (Pylint default); two functions with the same body of more than one line, or two branches of one conditional with the same multi-line body (Sonar). For blocks that look alike but have no shared rule, wait for the third copy (Rule of Three).
**Not a violation.** Look-alikes that would change for different reasons. Single-line bodies. Imports, declarations and field-by-field assignments. Test set-up kept explicit. Generated code. A copy kept on purpose with the reason written down.
**Fix.** Extract Function; Pull Up Method; Form Template Method; Extract Class.
**Example.**
```python
# bad
def book_room(r):  check_dates(r); price = r.nights * r.rate; charge(r.card, price)
def extend_stay(r): check_dates(r); price = r.nights * r.rate; charge(r.card, price)
# good
def charge_stay(r): check_dates(r); charge(r.card, r.nights * r.rate)
```
**Applies to.** code
**Severity.** high
**Source.** Jerzyk, [Duplicated Code](https://github.com/Luzkan/smells/blob/main/content/smells/duplicated-code.md); Pylint, [R0801](https://github.com/pylint-dev/pylint/blob/main/doc/data/messages/d/duplicate-code/details.rst); Sonar, [S4144](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S4144.html) and [S1871](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S1871.html); PMD, [CPD guide](https://github.com/pmd/pmd/blob/main/docs/pages/pmd/userdocs/cpd/cpd.md). The Rule of Three was seen only as a search extract.

### S6 Duplicated Knowledge (Don't Repeat Yourself)
**Rule.** State each business rule, limit, list of allowed values and format in one authoritative place, whatever form it takes.
**Violation.** The same decision appears twice or more, even in different wording or structure: a limit in a validator and again in a query, a status list in two modules, a formula in code and again in a report. Quote both places and say what must change in both. Two copies are enough. For plain strings, Sonar's S1192 reports from 3 uses of a literal of 5 or more characters.
**Not a violation.** Code that relies on an order another function happens to give: that is O16. Equal values with different meanings, such as a 14-day loan and a 14-day password expiry. A client-side check repeated on the server, if both come from one definition or the server is named as the authority. Expected values in tests. Text in log messages.
**Fix.** Extract Function, or name the value as a constant, and refer to it; Move Function to the owner; derive one form from the other.
**Example.**
```python
# bad
if len(member.loans) >= 5: refuse()                       # loans module
allowed = [m for m in members if len(m.loans) < 5]        # reports module
# good
class Member:
    def may_borrow(self): return len(self.loans) < MAX_LOANS
```
**Applies to.** both
**Severity.** high
**Source.** SonarJava, [S1192](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1192.html); PMD, [CPD guide](https://github.com/pmd/pmd/blob/main/docs/pages/pmd/userdocs/cpd/cpd.md), on copies drifting apart. The principle is Hunt and Thomas, *The Pragmatic Programmer*, seen only in search extracts. *97 Things Every Programmer Should Know*, [Don't Repeat Yourself](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_30/README.md). M. Fowler, [Avoiding Repetition](https://martinfowler.com/ieeeSoftware/repetition.pdf).

### S7 Shotgun Surgery (Solution Sprawl)
**Rule.** Let one likely change be made in one place.
**Violation.** Name one concrete change and list the units that must all be edited for it, where each holds a fragment of the same responsibility. Example: adding a payment method means editing the form, validator, fee table, receipt and export. Lanza and Marinescu's strategy asks for many callers in many classes but its "many" is relative; for this file, ask for 3 or more named units.
**Not a violation.** One new class plus one registration line. Edits a compiler or schema tool forces and finds. Layers that each gain their own part of a new feature. A rename. A widely used stable type, by its use alone. If the scattered pieces are the same rule, report S6; if they are the same switch, report S10.
**Fix.** Move Function and Move Field to gather the fragments; Combine Functions into Class; Inline Class for pieces too small to stand alone.
**Example.**
```text
# bad: add "gift card" -> edit CheckoutForm, FeeTable, ReceiptPrinter, RefundPolicy
# good: add class GiftCard(PaymentMethod) with fee(), receipt_line(), refund()
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Shotgun Surgery](https://github.com/Luzkan/smells/blob/main/content/smells/shotgun-surgery.md), citing Kerievsky and Wake. The detection strategy was seen only as a search extract.

### S8 Oddball Solution
**Rule.** Solve one recurring problem one way across the system.
**Violation.** Two mechanisms for the same job sit side by side with no reason given, such as two retry schemes, two ways to report failure from the same layer, or one module opening its own connection while the rest use an adapter. Point to both.
**Not a violation.** A migration in progress that names the way to be kept and who or what will finish it (an owner, a date, an issue). Different needs that are visible, such as streaming and batch. A difference the design explains. A difference in naming or layout only.
**Fix.** Substitute Algorithm so all use the better one; Unify Interfaces with Adapter.
**Example.**
```python
# bad
def find_room(id): return None if missing(id) else load(id)
def find_guest(id):
    if missing(id): raise NotFound(id)
# good: both raise NotFound, or both return an optional
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Oddball Solution](https://github.com/Luzkan/smells/blob/main/content/smells/oddball-solution.md), after Kerievsky, *Refactoring to Patterns*. [Software Engineering at Google, ch. 15, Deprecation](https://abseil.io/resources/swe-book/html/ch15.html).

### S9 Alternative Classes with Different Interfaces
**Rule.** Give classes that play the same role the same operations.
**Violation.** Two or more classes do the same job for the same callers but with different method names, argument orders or result types, so callers must know which one they hold.
**Not a violation.** Classes from different libraries that you do not control; report only the lack of an adapter, if callers handle both. Classes with similar names but different jobs. Classes never used in place of one another.
**Fix.** Change Function Declaration; Move Function; Extract Superclass or a shared interface.
**Example.**
```python
# bad
class EmailNotice: def send_mail(self, to, text)
class SmsNotice:   def push(self, text, number)
# good
class EmailNotice: def send(self, member, text)
class SmsNotice:   def send(self, member, text)
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Alternative Classes with Different Interfaces](https://github.com/Luzkan/smells/blob/main/content/smells/alternative-classes-with-different-interfaces.md).

## C. Conditionals on type, state and special cases

### S10 Repeated Switches (Switch Statements)
**Rule.** Make the choice on a given kind or status once.
**Violation.** The same set of cases, on the same field, is tested in two or more places by `if/elif`, `switch`, `match` or parallel lookup tables. Quote at least two. Wake accepts the first and objects at the second. In a design: several operations described as "depends on the type of X" with the same list of types.
**Not a violation.** A single switch. A switch in a factory or parser that selects the class to build. A switch over simple values with simple actions. Exhaustive matching on a closed set of variants that the compiler checks, where that is the style of the language; then list the sites and rate it low. A type test made in one place only: that is O23.
**Fix.** Replace Conditional with Polymorphism; Replace Type Code with Subclasses, State or Strategy; one lookup table that holds all the facts per case.
**Example.**
```python
# bad
def fee(b):   return 0 if b.kind == "member" else 10
def limit(b): return 5 if b.kind == "member" else 1
# good
class MemberPlan: fee = 0;  limit = 5
class GuestPlan:  fee = 10; limit = 1
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Conditional Complexity](https://github.com/Luzkan/smells/blob/main/content/smells/conditional-complexity.md), tracing Fowler 1999 and 2018, Mäntylä and Wake. The factory exception was seen only as a search extract.

### S12 Combinatorial Explosion
**Rule.** Model independent choices as separate parts that combine.
**Violation.** Classes, methods or cases exist for combinations of two or more independent choices, so one new option adds several units. Show the grid, for example names of the form `<Format><Channel>Report`.
**Not a violation.** Combinations with truly different behaviour. A fixed grid of two by two or smaller. Types produced by a generator.
**Fix.** Tease Apart Inheritance; Replace Superclass with Delegate, one object per choice.
**Example.**
```text
# bad
PdfEmailTicket, PdfPrintTicket, HtmlEmailTicket, HtmlPrintTicket, TextEmailTicket ...
# good
Ticket(format: Format, channel: Channel)
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Combinatorial Explosion](https://github.com/Luzkan/smells/blob/main/content/smells/combinatorial-explosion.md), after Wake, *Refactoring Workbook*.

### S13 Parallel Inheritance Hierarchies
**Rule.** Do not require a new subclass in one hierarchy for each new subclass in another.
**Violation.** Two hierarchies match one to one, often with the same prefixes, and each pair must be created together. List at least two pairs.
**Not a violation.** Subtypes in the second hierarchy that several of the first can share. Pairs forced by a framework, or by a boundary such as entity and transfer object. A test class for each class.
**Fix.** Let one hierarchy refer to the other, then Move Function and Move Field until one can be removed.
**Example.**
```text
# bad
HotelBooking/HotelBookingRules, FlightBooking/FlightBookingRules, CarBooking/CarBookingRules
# good
HotelBooking.check(), FlightBooking.check(), CarBooking.check()
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Parallel Inheritance Hierarchies](https://github.com/Luzkan/smells/blob/main/content/smells/parallel-inheritance-hierarchies.md). M. Fowler, [Beck Design Rules](https://martinfowler.com/bliki/BeckDesignRules.html), on parallel hierarchies as hidden duplication.

### S14 Special Case and repeated Null Check
**Rule.** Handle an absent or special value in one place, not in every caller.
**Violation.** The same test for null, a missing record or one named exception ("if customer is the walk-in customer") is followed by the same default action at two or more sites. Quote two. Or a flag such as `has_selection` exists only to say that a range, list or text is empty, and callers test it before the normal steps.
**Not a violation.** One check, or a check where the value enters the system. Different responses in different callers. An optional type that forces callers to decide. A recursive function's base case.
**Fix.** Represent "nothing" as an ordinary empty value that the normal code handles; Introduce Special Case (Null Object); return an optional type; Consolidate Conditional Expression.
**Example.**
```python
# bad (in three screens)
name = guest.name if guest else "Walk-in"
# good
class WalkIn(Guest): name = "Walk-in"
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Null Check](https://github.com/Luzkan/smells/blob/main/content/smells/null-check.md) and [Special Case](https://github.com/Luzkan/smells/blob/main/content/smells/special-case.md), after Wake. J. Ousterhout, [A Philosophy of Software Design, extract](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf), 6.8.

## D. Missing types

### S15 Primitive Obsession
**Rule.** Give a domain concept its own type when it has a format, a unit, a range or behaviour.
**Violation.** A string, number or map stands for such a concept and at least one of these shows: its rule is checked or parsed in more than one place; two values of different meaning can be swapped because they share a primitive type; a string holds one of a fixed set of values; a decision state is free text; a map is read and written with fixed literal keys (`person["last_name"]`) in more than one function, and no type lists them. In a design: `status: string` with its values described in prose, or money as a bare number beside a separate currency.
**Not a violation.** Free text, counts, flags and names with no rule. A primitive at the outer edge that is converted at once. A single local use. Wrapping every field for its own sake: O28 applies to a wrapper that adds nothing. A map whose keys are data, such as counts by word or prices by product code.
**Fix.** Replace Primitive with Object; for a fixed set of values, usually an enum.
**Example.**
```python
# bad
approval: str              # "yes", "ok", "rejected: too late"
# good
class Approval(Enum): PENDING = 1; APPROVED = 2; REJECTED = 3
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Primitive Obsession](https://github.com/Luzkan/smells/blob/main/content/smells/primitive-obsession.md), citing Mäntylä, Fowler and Kerievsky. M. Fowler, [To Be Explicit](https://martinfowler.com/ieeeSoftware/explicit.pdf).

### S16 Data Clumps
**Rule.** Make one object of values that always travel together.
**Violation.** The same group of 3 or more values appears together in 3 or more signatures, classes or records. Two values are enough when they are parts of one thing, such as start and end, amount and currency, or x and y. Fowler speaks of two or three values; the count of 3 places is this file's. List the places.
**Not a violation.** Values that meet in one signature only; its length belongs to the clean-code rules. Values that vary independently. A flat wire or table format that mirrors an outside contract.
**Fix.** Extract Class; Introduce Parameter Object; Preserve Whole Object. Then look for behaviour to move in.
**Example.**
```python
# bad
def reserve(room, start, end, zone): ...
def price(room, start, end, zone): ...
def overlaps(start, end, zone, other): ...
# good
def reserve(room, stay: Stay): ...
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Data Clump](https://github.com/Luzkan/smells/blob/main/content/smells/data-clump.md), citing Wake; PMD, [TooManyFields](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml), which gives city, state and zip as its example. M. Fowler, [Data Clump](https://martinfowler.com/bliki/DataClump.html).

### S17 Temporary Field
**Rule.** Keep only fields that hold meaning for the object's whole life.
**Violation.** A field is valid only in some states of the object and is empty otherwise. In code also: every method that uses the field assigns it before reading it (Sonar S1450, PMD SingularField). In a design: attributes marked "only when status is X", "only used by Y".
**Not a violation.** A field that one method sets only for the next method of the same call: that is C5. A cache with stated invalidation. An optional attribute of the real thing, such as a middle name or a return date. Fields filled by a framework at start-up.
**Fix.** Replace the field with a local variable; Extract Class for the fields and their algorithm; one type per state; Introduce Special Case.
**Example.**
```python
# bad
class Booking: cancel_reason = None; cancelled_by = None; cancelled_at = None
# good
class Booking: cancellation: Cancellation | None
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Temporary Field](https://github.com/Luzkan/smells/blob/main/content/smells/temporary-field.md); SonarJava, [S1450](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1450.html); PMD, [SingularField](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml).

## E. State and exposure

### S18 Mutable Data
**Rule.** Limit who can change a value and how; make value-like objects immutable.
**Violation.** One of these: public setters let callers skip a rule the object should keep; a shared object is changed by code that did not create it; a value type (date range, money, address) can be changed after creation; a field that should be fixed at creation, such as an id or author, can be reassigned.
**Not a violation.** An object whose rules live outside it, so that outside code changes its state: that is O21. Local variables. A builder. An entity that changes only through its own named operations. Measured performance needs that are written down. Mutable fields the language or mapper requires but outside code does not touch.
**Fix.** Remove Setting Method; Change Reference to Value; Encapsulate Variable; Separate Query from Modifier.
**Example.**
```python
# bad
stay.end = new_date           # shared by booking and invoice
# good
booking.change_stay(stay.until(new_date))   # Stay is frozen
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Mutable Data](https://github.com/Luzkan/smells/blob/main/content/smells/mutable-data.md), after Fowler 2018. M. Fowler, [Aliasing Bug](https://martinfowler.com/bliki/AliasingBug.html), on shared values.

### S19 Stored Derived Value
**Rule.** Compute a value that follows from other stored values; do not store it as a second truth.
**Violation.** A mutable field can be calculated from other fields of the same model, and code must keep the two in step. Name the formula and the field. In a design: `total` beside `lines`, `is_overdue` beside `due_date`, `count` beside a list.
**Not a violation.** A value frozen on purpose as a record of a moment, such as the price at time of sale. A cache or read model that says how it is refreshed. A derived value on an immutable object, computed once at creation. A running total or cached result kept for a stated cost, when its sources can be changed only through operations of the same object that also update it or mark it out of date.
**Fix.** Replace Derived Variable with Query.
**Example.**
```python
# bad
order.lines.append(line); order.total += line.total()
# good
class Order:
    def total(self): return sum(l.total() for l in self.lines)
```
**Applies to.** both
**Severity.** high
**Source.** Fowler's refactoring, listed as a fix for [Mutable Data](https://github.com/Luzkan/smells/blob/main/content/smells/mutable-data.md) in Jerzyk's catalogue. R. Nystrom, *Game Programming Patterns*, [Dirty Flag](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/dirty-flag.markdown).

### S20 Global Data
**Rule.** Do not keep changeable state where any code can reach it.
**Violation.** A module variable, public static field, singleton or registry is reassigned or mutated at run time and is reachable from unrelated modules. Linters report `global` updates (Pylint W0603) and non-final static fields that are not private (PMD MutableStaticState, Sonar S1444).
**Not a violation.** Constants and immutable configuration loaded once. Loggers. A cache private to one module whose effect callers cannot see. An object created once at start-up and passed in.
**Fix.** Encapsulate Variable; then pass it to those who need it.
**Example.**
```python
# bad
current_user = None
def borrow(book): book.lend_to(current_user)
# good
def borrow(book, member): book.lend_to(member)
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Global Data](https://github.com/Luzkan/smells/blob/main/content/smells/global-data.md); Pylint, [W0603](https://github.com/pylint-dev/pylint/blob/main/doc/user_guide/checkers/features.rst); PMD, [MutableStaticState](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml); SonarJava, [S1444](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1444.html). R. Nystrom, *Game Programming Patterns*, [Singleton](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/singleton.markdown).

### S21 Hidden Dependencies
**Rule.** Show in the constructor or signature everything a class or function needs from outside.
**Violation.** A body fetches a collaborator by itself: from a global, a service locator, a singleton, the environment, the clock, or by constructing a database or network client. The caller cannot tell from the signature. In a design: steps mention a collaborator or outside fact that the interface does not.
**Not a violation.** The start-up code that builds and wires objects. Creating plain values or collections. Pure library functions. A default argument that the caller can replace.
**Fix.** Inject Dependencies: Parameterize Constructor or Change Function Declaration.
**Example.**
```python
# bad
def is_overdue(self): return Clock.instance().today() > self.due
# good
def is_overdue(self, today): return today > self.due
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Hidden Dependencies](https://github.com/Luzkan/smells/blob/main/content/smells/hidden-dependencies.md), after S. Smith and Yu and Rajlich.

### S22 Indecent Exposure (needlessly public methods)
**Rule.** Make public only the methods that callers need.
**Violation.** A public method that only the class itself uses. Quote the method and the calls to it.
**Not a violation.** Members needed by a framework or a stated extension point. A design that does not mark visibility at all; do not guess. Open fields are O13, and a changeable part handed out is O14.
**Fix.** Hide Method.
**Example.**
```python
# bad
class Fine:
    def amount(self): return self.days_late() * DAILY_FINE
    def days_late(self): ...      # called only by amount
# good
class Fine:
    def amount(self): return self._days_late() * DAILY_FINE
    def _days_late(self): ...
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Indecent Exposure](https://github.com/Luzkan/smells/blob/main/content/smells/indecent-exposure.md), after Kerievsky.

### S23 Required Setup or Teardown (order of calls)
**Rule.** Do not leave callers to remember an order of calls or a clean-up.
**Violation.** Callers must make one call before another, or `close` after use, and nothing enforces it. Several callers repeating the same lines is the usual sign. In a design: "must be called after", "caller must first", with no type or check behind it.
**Not a violation.** A context manager, `using` or `try-with-resources` form. A step that returns the object needed by the next step. A wrong order that is refused with a clear error. A framework's life-cycle methods. An object that is not yet valid after its creation: that is O18.
**Fix.** Move the set-up inside; return a new type from the first step; offer a form that closes by itself.
**Example.**
```python
# bad
export = catalogue.open_export(); export.write(books)
export.close()                    # each caller must remember this
# good
with catalogue.export() as export: export.write(books)
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Required Setup or Teardown Code](https://github.com/Luzkan/smells/blob/main/content/smells/required-setup-or-teardown-code.md), after S. Smith.

### S35 Listener never removed (lapsed listener)
**Rule.** An object that subscribes to a longer-lived one must be unsubscribed when its own life ends.
**Violation.** A screen, session, request or other short-lived object registers a listener, observer or callback on an object that outlives it, and no code or described step removes it. Quote the registration and say what ends the listener's life.
**Not a violation.** A listener that lives as long as what it listens to, or as long as the program. A registration made once in the composition root. A weak reference, or a framework that removes the listener with the component. A one-shot listener.
**Fix.** Unsubscribe in the matching end step (`close`, `unmount`, the function that the effect returns), or have the subscription return an object that a scope closes.
**Example.**
```python
# bad
class SeatMap:
    def open(self): booking.on_change(self.redraw)      # each opening adds one more
# good
class SeatMap:
    def open(self):  self.sub = booking.on_change(self.redraw)
    def close(self): self.sub.cancel()
```
**Applies to.** both
**Severity.** medium
**Source.** R. Nystrom, Game Programming Patterns, [Observer](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/observer.markdown), "Remaining Problems": garbage collection does not help, because the subject still holds the listener.

## F. Coupling between classes

### S24 Message Chains (Law of Demeter)
**Rule.** Ask your direct collaborator for the result. Do not walk through it to reach strangers.
**Violation.** Code moves through 2 or more intermediate objects to reach data or behaviour, as in `a.b.c.d()` or the same path split over temporary variables, so it depends on each link. PMD's strict default allows one getter call on an untrusted value, and PMD itself warns that this gives many false alarms; this file asks for two.
**Not a violation.** Fluent builders, streams and query pipelines, where each call returns the same kind of thing. Collection access. Module paths. Walking a plain data tree such as parsed JSON or a syntax tree. A chain in code whose job is to map that structure.
**Fix.** Hide Delegate; or Extract Function and Move Function, so the work sits near the data.
**Example.**
```python
# bad
city = order.customer.address.city.name
# good
city = order.delivery_city()
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Message Chain](https://github.com/Luzkan/smells/blob/main/content/smells/message-chain.md); PMD, [LawOfDemeter](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml).

### S26 Insider Trading (Inappropriate Intimacy)
**Rule.** Let two classes deal with each other in one direction.
**Violation.** Two classes hold references to each other and each calls the other's detail. Quote a call in each direction.
**Not a violation.** Parts of one unit, such as nested classes. A two-way link needed for navigation, with one side in charge of keeping it consistent. A return link that no operation uses: that is A16. Cycles between modules: that is A15. Use of another object's private member: that is O15.
**Fix.** Move Function; Move Field; Hide Delegate; Change Bidirectional Association to Unidirectional.
**Example.**
```python
# bad
class Desk:
    def lend(self, id): self.shelf.take_out(id)
class Shelf:
    def take_out(self, id): ...; self.desk.add_to_count(1)
# good
class Desk:
    def lend(self, id): self.shelf.take_out(id); self.count += 1
class Shelf:
    def take_out(self, id): ...    # does not know the desk
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Insider Trading](https://github.com/Luzkan/smells/blob/main/content/smells/insider-trading.md).

### S27 Tramp Data
**Rule.** Do not route a value through units that have no use for it.
**Violation.** A parameter goes through 2 or more functions or objects in a row that only pass it on. The count is this file's. Name the path from origin to use.
**Not a violation.** One pass-through. A request context, cancellation token or transaction handle passed on by convention. Constructor injection at start-up. A parameter an interface requires and some implementations use.
**Fix.** Move Function so the user of the value gets it directly; Preserve Whole Object; give the value to the object that needs it when it is built. Do not replace it with a global (S20).
**Example.**
```python
# bad
checkout(cart, locale) -> build(cart, locale) -> receipt(cart, locale)
# good
checkout(cart, printer)       # printer was created with its locale
```
**Applies to.** both
**Severity.** low
**Source.** Jerzyk, [Tramp Data](https://github.com/Luzkan/smells/blob/main/content/smells/tramp-data.md), after McConnell, *Code Complete*.

## G. Inheritance

### S34 Subclasses that differ only in data
**Rule.** Kinds that differ only in fixed values are data. Make them records of one type, not subclasses.
**Violation.** Three or more subclasses of one parent add no operation and override nothing except to return or pass a different constant. Quote two of them. In a design: a list of subtypes whose descriptions differ only in numbers, texts or names.
**Not a violation.** A subclass whose overriding method runs different steps. Subclasses that a framework requires, such as exception types that callers catch by name. A small closed set that code matches by type.
**Fix.** Replace Subclass with Fields: one class for the thing, one record for its kind, and the thing holds a reference to its kind.
**Example.**
```python
# bad
class StandardRoom(Room): rate = 80;  beds = 2
class FamilyRoom(Room):   rate = 120; beds = 4
class DormRoom(Room):     rate = 25;  beds = 8
# good
class RoomKind: name; rate; beds          # rows in a table or settings
class Room:     number; kind: RoomKind
```
**Applies to.** both
**Severity.** medium
**Source.** R. Nystrom, Game Programming Patterns, [Type Object](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/type-object.markdown) (also on its limit: behaviour is harder to express as data) and [Subclass Sandbox](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/subclass-sandbox.markdown).

## H. More structure than needed

### S30 Lazy Element (Lazy Class)
**Rule.** Remove a class, function or layer that does not pay for itself.
**Violation.** A unit has one user, no rule or invariant, and little or no behaviour, and its content would read as well in place. Pylint's hint is under 2 public methods; do not report on that number alone.
**Not a violation.** A small type that carries a rule, a unit or a distinction of meaning (S15). An immutable record. An entry point, exception type, test double or framework hook. A one-method object used as a strategy or command.
**Fix.** Inline Class; Inline Function; Collapse Hierarchy.
**Example.**
```python
# bad
class TitleHolder:
    def __init__(self, title): self.title = title
# good
book.title
```
**Applies to.** both
**Severity.** low
**Source.** Jerzyk, [Lazy Element](https://github.com/Luzkan/smells/blob/main/content/smells/lazy-element.md); Pylint, [R0903](https://github.com/pylint-dev/pylint/blob/main/doc/user_guide/checkers/features.rst).

### S31 Speculative Generality
**Rule.** Add an option, parameter, hook or feature only when a present need uses it.
**Violation.** One of these: a parameter, option or hook that every known caller leaves at the same value; a class used only by tests; code or structure whose only stated purpose is a later feature ("in future", "might", "to allow for", "will be needed in version 2").
**Not a violation.** Published frameworks and libraries whose users need the hook. A requirement that the present piece of work must meet. A choice made with the future in mind that adds no complexity today, such as error messages kept in one lookup table. Refactoring and tests, which make later change cheaper. Something not visible in the part you were given; ask, do not report. An interface, base class or plug-in point with one user or implementation: that is O29.
**Fix.** Change Function Declaration, to remove the parameter; Inline Function; Inline Class; Remove Dead Code.
**Example.**
```python
# bad
def fine(days_late, currency="EUR", rounding=None): ...   # no caller passes either
# good
def fine(days_late): return days_late * DAILY_FINE
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Speculative Generality](https://github.com/Luzkan/smells/blob/main/content/smells/speculative-generality.md). The framework and test-only notes were seen only as search extracts. M. Fowler, [Yagni](https://martinfowler.com/bliki/Yagni.html).

### S32 The Wrong Abstraction
**Rule.** Undo shared code that needs a condition for each caller.
**Violation.** A shared function or base class takes flags or a caller's identity and branches on them, so different callers run mostly different paths. Name two callers and the branch each uses. In a design: one "common" component whose description lists exceptions per user.
**Not a violation.** One option that changes a detail. Data-driven behaviour with a single path. A dispatcher whose purpose is to choose. If the same condition occurs in several places, report S10. A lone boolean flag belongs to the clean-code rules.
**Fix.** Inline Function into each caller, delete the paths that caller does not use, then extract what is really common.
**Example.**
```python
# bad
def notice(m, is_fine=False, is_event=False, skip_name=False): ...
# good
def fine_notice(m, amount): ...
def event_notice(m, event): ...
```
**Applies to.** both
**Severity.** medium
**Source.** Sandi Metz, "The Wrong Abstraction", sandimetz.com; seen only as a search extract, as the site could not be opened. *97 Things Every Programmer Should Know*, [Beware the Share](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_07/README.md), on code that is alike by accident.

### S33 Dead Code
**Rule.** Delete what nothing uses.
**Violation.** Unreachable statements, commented-out code, private functions with no caller (Sonar S1144), or conditions that can never be true. In a design: an operation, field, event or status that no flow, caller or rule mentions.
**Not a violation.** A public API, entry point, event handler, or code called by reflection, templates or a framework. Serialisation hooks. Code whose callers may lie outside the part you were given; say so instead of reporting.
**Fix.** Remove Dead Code.
**Example.**
```python
# bad
def renew(loan):
    return loan.extend()
    log("renewed")            # never runs
# good
def renew(loan): return loan.extend()
```
**Applies to.** both
**Severity.** low
**Source.** Jerzyk, [Dead Code](https://github.com/Luzkan/smells/blob/main/content/smells/dead-code.md), after Wake and R. Martin; SonarJava, [S1144](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1144.html).

## Where the sources disagree

- **Is every copy bad?** The *Refactoring* tradition ranks duplication among the worst smells. Juergens and others found that inconsistent changes to copies are frequent and cause faults. Kapser and Godfrey found many copies harmless or useful, and Metz holds that a wrong abstraction costs more than a copy (all search extracts). Taken here: two statements of one rule are enough (S6); look-alikes wait for three (S5); a bad merge is itself reported (S32).
- **Switch statements.** The 1999 smell was read as a ban. Mäntylä objected to the name, and Fowler narrowed it to Repeated Switches in 2018. Taken here: only repetition counts (S10).
- **Message Chains against Middle Man.** Curing one creates the other. PMD ships a strict Demeter check and warns of its false alarms. A study of JHotDraw 5.1 judged at most 42 of 1215 Demeter warnings to be true (search extract). Taken here: a higher limit for chains (S24), a finding for a pass-through part only when at least half of it forwards and it adds nothing, and no report of a delegate that removes a chain (O6).
- **A need that is announced but not yet due.** Fowler's Yagni says to wait even when the need is certain, because the guess about its shape is often wrong and the extra code is carried meanwhile. The Open-Closed rule (A34) asks for one home for announced variants. Taken here: keep the choice in one place, but build the abstraction when the second case is being written (S31, O29).
- **Do smells do harm?** Palomba and others (395 releases of 30 projects) found smelly classes more prone to change and faults. Sjøberg and others found that none of 12 smells raised maintenance effort once file size and number of changes were allowed for, and Refused Bequest went with less effort (both search extracts). Taken here: severity follows how much a violation spreads change or allows wrong state. It is a judgement, not a measured value.
- **Thresholds.** Tools disagree: 20 public methods in Pylint, 35 methods in SonarJava, 10 in PMD. Taken here: a number supports a finding and never makes one alone, except where a rule says so.
- **Do people agree on what they see?** Mäntylä and Lassenius found good agreement on simple smells such as method length and poor agreement on ones such as Feature Envy (search extract). Taken here: every report must quote its evidence.
- **False alarms.** Fontana, Dietrich and others trace many to conscious choices (design patterns, language limits, frameworks, optimisation) and to generated code (search extract). These are the exceptions that recur in the rules above.

## Sources

### Opened
- M. Jerzyk, *Code Smells Catalog*, the source text of codesmells.org: [articles](https://github.com/Luzkan/smells/tree/main/content/smells) and parts of the [thesis](https://github.com/Luzkan/smells/blob/main/docs/thesis.pdf). It cites the primary book for each smell; Fowler, Beck, Mäntylä, Wake, Kerievsky, McConnell, R. Martin and S. Smith are reported here through it.
- PMD: [Java design rules](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml), [GodClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/GodClassRule.java), [CPD guide](https://github.com/pmd/pmd/blob/main/docs/pages/pmd/userdocs/cpd/cpd.md). Its thresholds cite pages of Lanza and Marinescu.
- SonarSource, sonar-java: rule texts [S1144](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1144.html), [S1192](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1192.html), [S1444](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1444.html), [S1448](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1448.html), [S1450](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1450.html), [S1820](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1820.html), and the [check sources](https://github.com/SonarSource/sonar-java/tree/master/java-checks/src/main/java/org/sonar/java/checks) for default limits.
- SonarSource, sonar-python: [S1871](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S1871.html), [S4144](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S4144.html).
- Pylint: [checker messages](https://github.com/pylint-dev/pylint/blob/main/doc/user_guide/checkers/features.rst), [design checker source](https://github.com/pylint-dev/pylint/blob/main/pylint/checkers/design_analysis.py), [duplicate-code note](https://github.com/pylint-dev/pylint/blob/main/doc/data/messages/d/duplicate-code/details.rst).
- Detekt: [default configuration](https://github.com/detekt/detekt/blob/main/detekt-core/src/main/resources/default-detekt-config.yml). Opened for comparison; no rule rests on it.
- M. Fowler: [Code Smell](https://martinfowler.com/bliki/CodeSmell.html), [Data Clump](https://martinfowler.com/bliki/DataClump.html), [Yagni](https://martinfowler.com/bliki/Yagni.html), [Beck Design Rules](https://martinfowler.com/bliki/BeckDesignRules.html), [Aliasing Bug](https://martinfowler.com/bliki/AliasingBug.html), [Avoiding Repetition](https://martinfowler.com/ieeeSoftware/repetition.pdf), [To Be Explicit](https://martinfowler.com/ieeeSoftware/explicit.pdf). The names in the "Fix" lines follow the second edition of *Refactoring*, by his [list of changes](https://martinfowler.com/articles/refactoring-2nd-changes.html); Hide Method and Change Bidirectional Association to Unidirectional are names from the first.
- J. Ousterhout, *A Philosophy of Software Design*, 2nd ed., [author's extract](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf).
- T. Winters, T. Manshreck and H. Wright, *Software Engineering at Google*, [ch. 15](https://abseil.io/resources/swe-book/html/ch15.html).
- R. Nystrom, *Game Programming Patterns*: [Observer](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/observer.markdown), [Singleton](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/singleton.markdown), [Subclass Sandbox](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/subclass-sandbox.markdown), [Type Object](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/type-object.markdown), and part of [Dirty Flag](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/dirty-flag.markdown).
- *97 Things Every Programmer Should Know*, edited by K. Henney: [Beware the Share](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_07/README.md), [Don't Repeat Yourself](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_30/README.md).

### Known, not opened
Read only as short extracts or summaries in web search results:
- [Refactoring.Guru](https://refactoring.guru/refactoring/smells) and [SourceMaking](https://sourcemaking.com/refactoring/smells) smell pages.
- S. Metz, [The Wrong Abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction).
- E. Figueiredo, [lecture on detection strategies](https://homepages.dcc.ufmg.br/~figueiredo/disciplinas/lectures/detection-strategy_v01.pdf), on Lanza and Marinescu.
- F. Palomba and others, [On the diffuseness and the impact on maintainability of code smells](https://fpalomba.github.io/pdf/Journals/J9.pdf).
- D. Sjøberg and others, [Quantifying the Effect of Code Smells on Maintenance Effort](https://www.mn.uio.no/ifi/personer/vit/dagsj/sjoberg.yamashita.anda.mockus.dyba.tse.2013.pdf).
- E. Juergens and others, [Do Code Clones Matter?](https://arxiv.org/abs/1701.05472); C. Kapser and M. Godfrey, "Cloning Considered Harmful" Considered Harmful.
- F. Arcelli Fontana, J. Dietrich and others, [Antipattern and Code Smell False Positives](https://ir.cwi.nl/pub/25394/paper.pdf).
- D. Speicher, [Did JHotDraw Respect the Law of Good Style?](https://arxiv.org/abs/2002.06191)
- M. Mäntylä and C. Lassenius, [Subjective evaluation of software evolvability using code smells](https://research.aalto.fi/en/publications/subjective-evaluation-of-software-evolvability-using-code-smells-/).

Books, known through the sources above:
- M. Fowler with K. Beck, *Refactoring*, 1999 and 2018.
- J. Kerievsky, *Refactoring to Patterns*.
- W. Wake, *Refactoring Workbook*.
- M. Lanza and R. Marinescu, *Object-Oriented Metrics in Practice*.
- A. Hunt and D. Thomas, *The Pragmatic Programmer*.
