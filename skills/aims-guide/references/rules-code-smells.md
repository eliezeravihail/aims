# Code smells: rules for review

These rules cover how responsibility, data and knowledge are spread over classes, modules and functions: behaviour in the wrong place, the same knowledge kept twice, coupling, conditionals on type, and abstraction nobody needs. A smell is a sign that calls for a look, so report a violation only when the evidence named in the rule can be quoted, and drop it when a listed exception fits.

## A. Responsibility in the wrong place

### S1 Feature Envy
**Rule.** Put a computation or decision on the object that owns the data it uses.
**Violation.** A method reads several fields or getters of one other object and few or none of its own, then calculates or decides from them. Lanza and Marinescu's strategy combines three signs: more than a "few" foreign attributes used, under one third of the attributes used belong to the method's own class, and the foreign ones come from few classes. Their "few" is 2 to 5, as quoted in PMD's source; PMD's metric notes call more than 3 per operation suspicious. In a design: a service operation whose stated steps only read and judge one object's data.
**Not a violation.** Behaviour kept apart on purpose so it can vary (Strategy, Visitor). Mapping, serialising or displaying an object at a boundary. A function that combines data from several objects, none of which owns the result. Passing values on without deciding anything. One or two reads.
**Fix.** Move Method (Move Function); Extract Method first if only part of the method is envious.
**Example.**
```python
# bad
class Checkout:
    def line_total(self, line):
        return line.price * line.quantity * (1 - line.discount)
# good
class OrderLine:
    def total(self):
        return self.price * self.quantity * (1 - self.discount)
```
**Applies to.** both
**Severity.** high
**Source.** Fowler and Beck, *Refactoring*, as catalogued by M. Jerzyk, [Feature Envy](https://github.com/Luzkan/smells/blob/main/content/smells/feature-envy.md); PMD, [JavaMetrics](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/metrics/JavaMetrics.java) and [GodClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/GodClassRule.java). The one-third limit and the Strategy/Visitor exception were seen only as search extracts.

### S2 Data Class (Anemic Domain Model, Fate over Action)
**Rule.** Give an object that has rules the operations that enforce them. Do not leave it as fields that other code reads, judges and changes.
**Violation.** Two things together. (1) The type has only fields, getters and setters. PMD's test: under one third of its public methods do real work, it has more than 3 public fields plus accessors, and its complexity is low. (2) Code outside the type checks its state, computes from it or changes it. Quote that outside code. In a design: an entity listed with attributes only, while a "service" or "manager" lists its rules and state changes.
**Not a violation.** Immutable value records, transfer objects, request and response shapes, configuration, event payloads, query results, and rows inside a persistence layer. Programs written as pure functions over immutable data, if each rule lives in one place. A type with only sign (1): there is no violation without the misplaced behaviour.
**Fix.** Move Method into the class; Encapsulate Field; Remove Setting Method.
**Example.**
```python
# bad
if loan.status == "open" and loan.renewals < 2:    # in LoanService
    loan.renewals += 1
# good
class Loan:
    def renew(self):
        if self.status != "open" or self.renewals >= 2:
            raise RenewalRefused()
        self.renewals += 1
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Fate over Action](https://github.com/Luzkan/smells/blob/main/content/smells/fate-over-action.md); PMD, [DataClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/DataClassRule.java) and its [description](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml).

### S3 Large Class (God Class, Blob)
**Rule.** Split a class that centralises unrelated work or runs other classes by handling their data.
**Violation.** Methods fall into two or more groups that share no fields, or one class makes most decisions while its collaborators only hold data. Name the groups or the collaborators. Size supports the case. Default limits differ: public methods over 20 (Pylint), methods over 35 (SonarJava), fields over 15 (PMD) or 20 (SonarJava). PMD's God Class, after Lanza and Marinescu, needs all three of: total complexity of 47 or more, more than 5 foreign attributes used, and under one third of method pairs sharing a field.
**Not a violation.** Size alone. A facade that only delegates. A broad but cohesive type, such as a collection or matrix. Generated code, parsers and test classes. A class that wires the application together.
**Fix.** Extract Class, one per group; Extract Subclass; Move Method to the data holders.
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
**Not a violation.** Equal values with different meanings, such as a 14-day loan and a 14-day password expiry. A client-side check repeated on the server, if both come from one definition or the server is named as the authority. Expected values in tests. Text in log messages.
**Fix.** Extract Function or Extract Constant and refer to it; Move Function to the owner; derive one form from the other.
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
**Source.** SonarJava, [S1192](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1192.html); PMD, [CPD guide](https://github.com/pmd/pmd/blob/main/docs/pages/pmd/userdocs/cpd/cpd.md), on copies drifting apart. The principle is Hunt and Thomas, *The Pragmatic Programmer*, seen only in search extracts.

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
**Not a violation.** A migration in progress that is stated as such. Different needs that are visible, such as streaming and batch. A difference the design explains. A difference in naming or layout only.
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
**Source.** Jerzyk, [Oddball Solution](https://github.com/Luzkan/smells/blob/main/content/smells/oddball-solution.md), after Kerievsky, *Refactoring to Patterns*.

### S9 Alternative Classes with Different Interfaces
**Rule.** Give classes that play the same role the same operations.
**Violation.** Two or more classes do the same job for the same callers but with different method names, argument orders or result types, so callers must know which one they hold.
**Not a violation.** Classes from different libraries that you do not control; report only the lack of an adapter, if callers handle both. Classes with similar names but different jobs. Classes never used in place of one another.
**Fix.** Rename Method (Change Function Declaration); Move Function; Extract Superclass or a shared interface.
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
**Not a violation.** A single switch. A switch in a factory or parser that selects the class to build. A switch over simple values with simple actions. Exhaustive matching on a closed set of variants that the compiler checks, where that is the style of the language; then list the sites and rate it low.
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

### S11 Type Tests (Missing Hierarchy, Unexploited Encapsulation)
**Rule.** Call an operation on the object. Do not ask what class it is and then act for it.
**Violation.** Code uses `isinstance`, `instanceof`, a downcast or a class-name comparison to choose behaviour among types you own. The Designite detector reports a method that tests 2 or more such types. In a design: a caller that takes a general interface but whose steps name its implementations.
**Not a violation.** Tests on values arriving from outside, such as decoded JSON. Equality methods. Exception handlers. Serialisers. Pattern matching on a sealed set, as in S10. Types from a library you cannot extend. If the same test is repeated in several places, report S10 only.
**Fix.** Replace Conditional with Polymorphism; Move Method; Extract Superclass if no common type exists.
**Example.**
```python
# bad
if isinstance(room, Suite): price = room.rate + room.lounge_fee
elif isinstance(room, Dorm): price = room.bed_rate
# good
price = room.price()
```
**Applies to.** both
**Severity.** high
**Source.** Suryanarayana, Samarthyam and Sharma's design smells as implemented in DesigniteJava, [HierarchySmellDetector](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/HierarchySmellDetector.java) and [EncapsulationSmellDetector](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/EncapsulationSmellDetector.java).

### S12 Combinatorial Explosion
**Rule.** Model independent choices as separate parts that combine.
**Violation.** Classes, methods or cases exist for combinations of two or more independent choices, so one new option adds several units. Show the grid, for example names of the form `<Format><Channel>Report`.
**Not a violation.** Combinations with truly different behaviour. A fixed grid of two by two or smaller. Types produced by a generator.
**Fix.** Tease Apart Inheritance; Replace Inheritance with Delegation, one object per choice.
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
**Fix.** Let one hierarchy refer to the other, then Move Method and Move Field until one can be removed.
**Example.**
```text
# bad
HotelBooking/HotelBookingRules, FlightBooking/FlightBookingRules, CarBooking/CarBookingRules
# good
HotelBooking.check(), FlightBooking.check(), CarBooking.check()
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Parallel Inheritance Hierarchies](https://github.com/Luzkan/smells/blob/main/content/smells/parallel-inheritance-hierarchies.md).

### S14 Special Case and repeated Null Check
**Rule.** Handle an absent or special value in one place, not in every caller.
**Violation.** The same test for null, a missing record or one named exception ("if customer is the walk-in customer") is followed by the same default action at two or more sites. Quote two.
**Not a violation.** One check, or a check where the value enters the system. Different responses in different callers. An optional type that forces callers to decide. A recursive function's base case.
**Fix.** Introduce Special Case (Null Object); Introduce Optional; Consolidate Conditional Expression.
**Example.**
```python
# bad (in three screens)
name = guest.name if guest else "Walk-in"
# good
class WalkIn(Guest): name = "Walk-in"
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Null Check](https://github.com/Luzkan/smells/blob/main/content/smells/null-check.md) and [Special Case](https://github.com/Luzkan/smells/blob/main/content/smells/special-case.md), after Wake.

## D. Missing types

### S15 Primitive Obsession
**Rule.** Give a domain concept its own type when it has a format, a unit, a range or behaviour.
**Violation.** A string, number or map stands for such a concept and at least one of these shows: its rule is checked or parsed in more than one place; two values of different meaning can be swapped because they share a primitive type; a string holds one of a fixed set of values; a decision state is free text. In a design: `status: string` with its values described in prose, or money as a bare number beside a separate currency.
**Not a violation.** Free text, counts, flags and names with no rule. A primitive at the outer edge that is converted at once. A single local use. Wrapping every field for its own sake: S30 applies to a wrapper that adds nothing.
**Fix.** Replace Primitive with Object (Replace Data Value with Object); Replace Type Code with Class, usually an enum.
**Example.**
```python
# bad
approval: str              # "yes", "ok", "rejected: too late"
# good
class Approval(Enum): PENDING = 1; APPROVED = 2; REJECTED = 3
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Primitive Obsession](https://github.com/Luzkan/smells/blob/main/content/smells/primitive-obsession.md), citing Mäntylä, Fowler and Kerievsky.

### S16 Data Clumps
**Rule.** Make one object of values that always travel together.
**Violation.** The same group of 3 or more values appears together in 3 or more signatures, classes or records. The count is this file's; the sources only say "often together". Two values are enough when neither means anything alone, such as amount and currency. List the places.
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
**Source.** Jerzyk, [Data Clump](https://github.com/Luzkan/smells/blob/main/content/smells/data-clump.md), citing Wake; PMD, [TooManyFields](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml), which gives city, state and zip as its example.

### S17 Temporary Field
**Rule.** Keep only fields that hold meaning for the object's whole life.
**Violation.** A field is set or valid only during one operation or in some states, and is empty otherwise. In code: every method that uses the field assigns it before reading it (Sonar S1450, PMD SingularField). In a design: attributes marked "only when status is X", "only used by Y".
**Not a violation.** A cache with stated invalidation. An optional attribute of the real thing, such as a middle name or a return date. Fields filled by a framework at start-up.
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
**Not a violation.** Local variables. A builder. An entity that changes only through its own named operations. Measured performance needs that are written down. Mutable fields the language or mapper requires but outside code does not touch.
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
**Source.** Jerzyk, [Mutable Data](https://github.com/Luzkan/smells/blob/main/content/smells/mutable-data.md), after Fowler 2018.

### S19 Stored Derived Value
**Rule.** Compute a value that follows from other stored values; do not store it as a second truth.
**Violation.** A mutable field can be calculated from other fields of the same model, and code must keep the two in step. Name the formula and the field. In a design: `total` beside `lines`, `is_overdue` beside `due_date`, `count` beside a list.
**Not a violation.** A value frozen on purpose as a record of a moment, such as the price at time of sale. A cache or read model that says how it is refreshed. A derived value on an immutable object, computed once at creation.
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
**Source.** Fowler's refactoring, listed as a fix for [Mutable Data](https://github.com/Luzkan/smells/blob/main/content/smells/mutable-data.md) in Jerzyk's catalogue.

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
**Source.** Jerzyk, [Global Data](https://github.com/Luzkan/smells/blob/main/content/smells/global-data.md); Pylint, [W0603](https://github.com/pylint-dev/pylint/blob/main/doc/user_guide/checkers/features.rst); PMD, [MutableStaticState](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml); SonarJava, [S1444](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1444.html).

### S21 Hidden Dependencies
**Rule.** Show in the constructor or signature everything a class or function needs from outside.
**Violation.** A body fetches a collaborator by itself: from a global, a service locator, a singleton, the environment, the clock, or by constructing a database or network client. The caller cannot tell from the signature. In a design: steps mention a collaborator or outside fact that the interface does not.
**Not a violation.** The start-up code that builds and wires objects. Creating plain values or collections. Pure library functions. A default argument that the caller can replace.
**Fix.** Inject Dependencies: Parameterize Constructor or Add Parameter.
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

### S22 Indecent Exposure (Deficient Encapsulation)
**Rule.** Make public only what callers need, and never hand out a changeable internal.
**Violation.** One of these: a mutable public field (Designite reports from the first public field); a getter returns the live internal list or map, or a constructor stores the caller's (Sonar S2384); a public method that only the class itself uses.
**Not a violation.** Read-only fields of an immutable record. Returning a copy or read-only view. Python attributes no outside code writes to. Members needed by a framework or a stated extension point. A design that does not mark visibility at all; do not guess.
**Fix.** Encapsulate Field (Variable); Encapsulate Collection; Hide Method.
**Example.**
```python
# bad
order.lines.append(line)      # skips the "order is closed" check
# good
order.add_line(line)          # order.lines returns a tuple
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Indecent Exposure](https://github.com/Luzkan/smells/blob/main/content/smells/indecent-exposure.md), after Kerievsky; [DesigniteJava](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/EncapsulationSmellDetector.java); SonarJava, [S2384](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2384.html).

### S23 Required Setup or Teardown (order of calls)
**Rule.** Make an object usable once created, and make it clean up after itself.
**Violation.** Callers must call `init`, `set_x`, `open` or `validate` before the real method, or `close` after it, and nothing enforces it. Several callers repeating the same lines is the usual sign. In a design: "must be called after", "caller must first", with no type or check behind it.
**Not a violation.** A context manager, `using` or `try-with-resources` form. A step that returns the object needed by the next step. A wrong order that is refused with a clear error. A framework's life-cycle methods.
**Fix.** Replace Constructor with Factory Method; move the set-up inside; return a new type from the first step.
**Example.**
```python
# bad
r = Reservation(); r.set_room(room); r.check(); r.save()
# good
r = Reservation.make(room, stay)   # checked on creation
store.save(r)
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Required Setup or Teardown Code](https://github.com/Luzkan/smells/blob/main/content/smells/required-setup-or-teardown-code.md), after S. Smith.

## F. Coupling between classes

### S24 Message Chains (Law of Demeter)
**Rule.** Ask your direct collaborator for the result. Do not walk through it to reach strangers.
**Violation.** Code moves through 2 or more intermediate objects to reach data or behaviour, as in `a.b.c.d()` or the same path split over temporary variables, so it depends on each link. PMD's strict default allows one getter call on an untrusted value, and PMD itself warns that this gives many false alarms; this file asks for two.
**Not a violation.** Fluent builders, streams and query pipelines, where each call returns the same kind of thing. Collection access. Module paths. Walking a plain data tree such as parsed JSON or a syntax tree. A chain in code whose job is to map that structure.
**Fix.** Hide Delegate; or Extract Method and Move Method, so the work sits near the data.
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

### S25 Middle Man
**Rule.** Remove a class that mostly passes calls on.
**Violation.** Half or more of its public methods only forward to one other object with the same arguments (Fowler's "half", as reported in the catalogue), and the class adds no check, translation, choice or protection. In a design: a service whose operations mirror the store's one for one.
**Not a violation.** Proxy, Decorator, Adapter and Facade that add access control, caching, translation or a simpler view. A layer boundary the design states and uses. One or two delegating methods added to avoid a chain.
**Fix.** Remove Middle Man; Inline Method; Inline Class.
**Example.**
```python
# bad
class BookService:
    def get(self, id): return self.store.get(id)
    def save(self, b): return self.store.save(b)
# good: callers use BookStore
```
**Applies to.** both
**Severity.** low
**Source.** Jerzyk, [Middle Man](https://github.com/Luzkan/smells/blob/main/content/smells/middle-man.md), citing Fowler and Mäntylä. The pattern exceptions were seen only as a search extract.

### S26 Insider Trading (Inappropriate Intimacy)
**Rule.** Let classes deal with each other through public operations, in one direction.
**Violation.** One class reads or writes another's private members (Pylint W0212: a leading-underscore member used outside its class or subclasses), or two classes hold references to each other and each calls the other's detail. In a design: A's steps rely on how B stores its data.
**Not a violation.** Parts of one unit, such as a collection and its iterator, or nested classes. Tests, though they deserve a note. A two-way link needed for navigation, with one side in charge of keeping it consistent. Cycles between packages; those belong to the architecture rules.
**Fix.** Move Method; Move Field; Hide Delegate; Change Bidirectional Association to Unidirectional.
**Example.**
```python
# bad
class Desk:
    def give(self, shelf, id): del shelf._books[id]
# good
class Desk:
    def give(self, shelf, id): shelf.remove(id)
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Insider Trading](https://github.com/Luzkan/smells/blob/main/content/smells/insider-trading.md); Pylint, [W0212](https://github.com/pylint-dev/pylint/blob/main/doc/user_guide/checkers/features.rst).

### S27 Tramp Data
**Rule.** Do not route a value through units that have no use for it.
**Violation.** A parameter goes through 2 or more functions or objects in a row that only pass it on. The count is this file's. Name the path from origin to use.
**Not a violation.** One pass-through. A request context, cancellation token or transaction handle passed on by convention. Constructor injection at start-up. A parameter an interface requires and some implementations use.
**Fix.** Move Method so the user of the value gets it directly; Preserve Whole Object; give the value to the object that needs it when it is built. Do not replace it with a global (S20).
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

### S28 Refused Bequest (Broken or Rebellious Hierarchy)
**Rule.** Inherit only when the subclass supports everything its parent promises.
**Violation.** A subclass overrides an inherited operation with an empty body or only an error (the Designite test), demands more arguments than the parent (Sonar S2638), or extends a class only to borrow helper code. In a design: "X is a Y, except it cannot ...".
**Not a violation.** Implementing an abstract method. An empty override of an optional hook the parent documents. An abstract base raising "not implemented" in its own method. Leaving some inherited code unused while still honouring the interface: Fowler treats this as weak.
**Fix.** Replace Subclass or Superclass with Delegate; Push Down Method; Push Down Field; split the interface.
**Example.**
```python
# bad
class ReferenceBook(LendableBook):
    def lend(self, m): raise NotSupported()
# good
class Book: ...
class LendableBook(Book): def lend(self, m): ...
class ReferenceBook(Book): ...
```
**Applies to.** both
**Severity.** high
**Source.** Jerzyk, [Refused Bequest](https://github.com/Luzkan/smells/blob/main/content/smells/refused-bequest.md), citing Fowler and Mäntylä; [DesigniteJava](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/HierarchySmellDetector.java); Sonar, [S2638](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S2638.html).

### S29 Base Class Depends on Subclass, and Deep Hierarchy
**Rule.** Keep a parent ignorant of its children, and keep the tree shallow.
**Violation.** The parent names, imports, constructs or tests for one of its subclasses. Or the project's own ancestors form a deep chain: more than 5 levels (SonarJava S110), more than 6 (Designite), more than 7 (Pylint). Use 5 here.
**Not a violation.** A closed set of variants declared together with the parent (sealed types). A factory in a separate place. Ancestors that come from a framework or the standard library. Calling an abstract method that children fill in.
**Fix.** Replace Conditional with Polymorphism; move creation to a factory; Collapse Hierarchy; Replace Superclass with Delegate.
**Example.**
```python
# bad
class Payment:
    def fee(self): return 2 if isinstance(self, CardPayment) else 0
# good
class Payment: def fee(self): return 0
class CardPayment(Payment): def fee(self): return 2
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Base Class depends on Subclass](https://github.com/Luzkan/smells/blob/main/content/smells/base-class-depends-on-subclass.md), after R. Martin; SonarJava, [S110](https://github.com/SonarSource/sonar-java/blob/master/java-checks/src/main/java/org/sonar/java/checks/DepthOfInheritanceTreeCheck.java); Pylint, [design checker](https://github.com/pylint-dev/pylint/blob/main/pylint/checkers/design_analysis.py); [Designite thresholds](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/ThresholdsDTO.java).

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
**Rule.** Add an extension point, parameter or abstraction when a present need uses it.
**Violation.** One of these: an interface or abstract class with one implementation and no stated second; a parameter, option or hook that every known caller leaves at the same value; a class used only by tests; wording such as "in future", "might" or "to allow for" with no requirement behind it.
**Not a violation.** A single-implementation interface that separates the core from an outside system, or that has a test double in real use. Published frameworks and libraries whose users need the hook. A stated, dated requirement. Something not visible in the part you were given; ask, do not report.
**Fix.** Collapse Hierarchy; Inline Class; Inline Function; Remove Parameter (Change Function Declaration); Remove Dead Code.
**Example.**
```python
# bad
class AbstractFineStrategyFactory(ABC): ...   # one subclass, one product
# good
def fine(days_late): return days_late * DAILY_FINE
```
**Applies to.** both
**Severity.** medium
**Source.** Jerzyk, [Speculative Generality](https://github.com/Luzkan/smells/blob/main/content/smells/speculative-generality.md). The framework and test-only notes were seen only as search extracts.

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
**Source.** Sandi Metz, "The Wrong Abstraction", sandimetz.com; seen only as a search extract, as the site could not be opened.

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

- **Is a data class wrong in itself?** Fowler's Getter Eradicator page calls a class of only fields and accessors almost always a sign of trouble (search extract). Jerzyk argues that immutable records and transfer objects are sound and the fault is behaviour kept elsewhere. Taken here: S2 needs both the bare data and the misplaced behaviour.
- **Tell, Don't Ask.** Some use it to ban getters. Fowler says he does not follow it as a rule, because objects may well work together by giving information; he prefers keeping data and behaviour together (search extract). Taken here: reading a value is fine, deciding for its owner is not (S1, S2).
- **Is every copy bad?** The *Refactoring* tradition ranks duplication among the worst smells. Juergens and others found that inconsistent changes to copies are frequent and cause faults. Kapser and Godfrey found many copies harmless or useful, and Metz holds that a wrong abstraction costs more than a copy (all search extracts). Taken here: two statements of one rule are enough (S6); look-alikes wait for three (S5); a bad merge is itself reported (S32).
- **Switch statements.** The 1999 smell was read as a ban. Mäntylä objected to the name, and Fowler narrowed it to Repeated Switches in 2018. Taken here: only repetition counts (S10).
- **Message Chains against Middle Man.** Curing one creates the other. PMD ships a strict Demeter check and warns of its false alarms. A study of JHotDraw 5.1 judged at most 42 of 1215 Demeter warnings to be true (search extract). Taken here: a higher limit for chains, low severity for middle men, and no report of a delegate that removes a chain.
- **One implementation, one interface.** *Refactoring* treats unused generality as waste; ports-and-adapters design is commonly held to accept a single-implementation interface at an outer boundary (no source opened for this). Taken here: allowed at the boundary, reported inside it (S31).
- **Do smells do harm?** Palomba and others (395 releases of 30 projects) found smelly classes more prone to change and faults. Sjøberg and others found that none of 12 smells raised maintenance effort once file size and number of changes were allowed for, and Refused Bequest went with less effort (both search extracts). Taken here: severity follows how much a violation spreads change or allows wrong state. It is a judgement, not a measured value.
- **Thresholds.** Tools disagree: 20 public methods in Pylint, 35 methods in SonarJava, 10 in PMD. Taken here: a number supports a finding and never makes one alone, except where a rule says so.
- **Do people agree on what they see?** Mäntylä and Lassenius found good agreement on simple smells such as method length and poor agreement on ones such as Feature Envy (search extract). Taken here: every report must quote its evidence.
- **False alarms.** Fontana, Dietrich and others trace many to conscious choices (design patterns, language limits, frameworks, optimisation) and to generated code (search extract). These are the exceptions that recur in the rules above.

## Sources

### Opened
- M. Jerzyk, *Code Smells Catalog*, the source text of codesmells.org: [articles](https://github.com/Luzkan/smells/tree/main/content/smells) and parts of the [thesis](https://github.com/Luzkan/smells/blob/main/docs/thesis.pdf). It cites the primary book for each smell; Fowler, Beck, Mäntylä, Wake, Kerievsky, McConnell, R. Martin and S. Smith are reported here through it.
- PMD: [Java design rules](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/resources/META-INF/pmd/category/java/design.xml), [GodClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/GodClassRule.java), [DataClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/DataClassRule.java), [JavaMetrics](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/metrics/JavaMetrics.java), [CPD guide](https://github.com/pmd/pmd/blob/main/docs/pages/pmd/userdocs/cpd/cpd.md). Its thresholds cite pages of Lanza and Marinescu.
- T. Sharma, DesigniteJava: [README](https://github.com/tushartushar/DesigniteJava/blob/master/README.md), [detectors](https://github.com/tushartushar/DesigniteJava/tree/master/src/Designite/smells/designSmells), [thresholds](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/ThresholdsDTO.java).
- SonarSource, sonar-java: rule texts [S110](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S110.html), [S1144](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1144.html), [S1192](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1192.html), [S1444](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1444.html), [S1448](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1448.html), [S1450](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1450.html), [S1820](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1820.html), [S2384](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2384.html), and the [check sources](https://github.com/SonarSource/sonar-java/tree/master/java-checks/src/main/java/org/sonar/java/checks) for default limits.
- SonarSource, sonar-python: [S1871](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S1871.html), [S2638](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S2638.html), [S4144](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S4144.html).
- Pylint: [checker messages](https://github.com/pylint-dev/pylint/blob/main/doc/user_guide/checkers/features.rst), [design checker source](https://github.com/pylint-dev/pylint/blob/main/pylint/checkers/design_analysis.py), [duplicate-code note](https://github.com/pylint-dev/pylint/blob/main/doc/data/messages/d/duplicate-code/details.rst).
- Detekt: [default configuration](https://github.com/detekt/detekt/blob/main/detekt-core/src/main/resources/default-detekt-config.yml). Opened for comparison; no rule rests on it.

### Known, not opened
Read only as short extracts or summaries in web search results:
- M. Fowler: [Code Smell](https://martinfowler.com/bliki/CodeSmell.html), [Tell Dont Ask](https://martinfowler.com/bliki/TellDontAsk.html), [Getter Eradicator](https://martinfowler.com/bliki/GetterEradicator.html), [Anemic Domain Model](https://martinfowler.com/bliki/AnemicDomainModel.html).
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
- G. Suryanarayana, G. Samarthyam and T. Sharma, *Refactoring for Software Design Smells*.
- A. Hunt and D. Thomas, *The Pragmatic Programmer*.
