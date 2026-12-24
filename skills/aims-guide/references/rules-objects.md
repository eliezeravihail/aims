# Abstraction, encapsulation and objects: rules for review

These rules cover how a system is built in levels of abstraction, how one object is built and used, and when a type is worth making. They apply to
designs and to code. Report a violation only when the evidence named in the rule can be quoted, and drop it when a listed exception fits.

One fault gets one finding. Neighbours not covered here: the domain model's entities, values and aggregates, the direction of links between modules, module boundaries
and storage ports (A rules, `rules-clean-architecture.md`); duplication, large classes, repeated switches, message chains, missing types and required clean-up (S rules, `rules-code-smells.md`);
function length, names, comments, tests and swallowed errors (C rules, `rules-clean-code.md`). If you hold several files and a rule here fits the same fault as a rule there, report the rule here,
unless it names another owner.

## A. Levels of abstraction

A level is a set of parts that solves its share of the problem in one vocabulary and offers the result to the level above. To find
the levels, list the parts and who calls whom; a part that calls another for a service is above it. If the design comes with a map of
its levels, start from that map and check it against the declarations.

**The reading test, used by O1 to O9.** Go top-down, one level at a time. (1) Write one or two sentences that say what the level does,
using only the document's or the code's own names. (2) List the nouns and verbs of its public operations, parameters, results and
errors. (3) Mark every word that belongs to a level further down: a storage, transport, file or library word in a business level, a
database column in a report. Each marked word is a candidate; the rule that owns it depends on where it stands. In the whole job of a part
with no level below: O1. In a parameter, result or name: O2. In an error: O3. In a group of public operations: O4. In the steps of one
operation: O5. Report one finding for one word, under the first rule that fits.

### O1 Stratified design (a level for each vocabulary)
**Rule.** Build the system as a sequence of levels. Each level solves its part in its own terms and treats what the level below offers as given.
**Violation.** One part does by itself work that belongs to three or more vocabularies, with no part between them: business terms (`refund`, `loan`), a data or message format (`json`, `csv`, `column`), and a mechanism (`socket`, `cursor`, `bytes`, `retry`). Quote one line or one listed duty for each. Or: the top level cannot be described in two sentences without a lower word. This is the sign of too few levels. (The count of three is a working limit for this file.)
**Not a violation.** A small script or a single-purpose tool whose whole job is the mechanism. The place where the program is wired together, which must name everything. A part that names a lower part only to call it. Two vocabularies where one is the plain language, such as lists and numbers. A document that says the inside of a part is left open.
**Fix.** Extract Class for the lower vocabulary, or Extract Function first; give the new part an interface in terms the upper one already uses.
**Example.**
```
# bad: one object, from business down to bytes
Library.lend(book, member):
    checks the member's limit; builds a JSON record;
    opens a socket, sends it, retries on timeout
# good
Library.lend(book, member)    # speaks of books, members, limits
LoanLog.record(loan)          # speaks of loans and records
Channel.send(message)         # speaks of messages, timeouts
```
**Applies to.** `both`
**Severity.** `high`
**Source.** H. Abelson and G. J. Sussman, *Structure and Interpretation of Computer Programs*, [section 2.2](https://raw.githubusercontent.com/sarabander/sicp/master/html/2_002e2.xhtml), on stratified design; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (the design should be stratified into layers); S. McConnell, [Design in Construction](https://www.microsoftpressstore.com/articles/article.aspx?p=2222451&seqNum=3) (search extract); E. W. Dijkstra, *The Structure of the "THE"-Multiprogramming System* (search extract).

### O2 Abstraction barrier (no lower-level terms in the interface)
**Rule.** Name operations, parameters and results in the terms of the level that offers them. Keep how it is done below the barrier.
**Violation.** A public name, parameter or result carries a term of the implementation or of a level below. Typical words: `row`, `cursor`, `sql`, `http_response`, `path`, `hash_map`, `linked_list`, `cache_key`, or a library's own type. Test: replace the storage, the format or the data structure in thought. If a signature must change with it, that signature leaks. Quote the signature and the word.
**Not a violation.** A level whose own subject is that mechanism: a file reader may speak of paths, a web handler of requests. Standard types that callers think in, such as a list of orders or a date. A name that states an honest limit the caller needs (O9). A term used only inside a body. When the leaked type creates a wrong-way link between modules, the architecture rules own the link (A12, A13).
**Fix.** Change Function Declaration; replace the leaked type with a type of the level (Introduce Parameter Object, Replace Primitive with Object); move the translation below.
**Example.**
```
# bad
class Bookings:
    def find(self, sql_where) -> list[Row]: ...
# good
class Bookings:
    def on(self, day) -> list[Booking]: ...
```
**Applies to.** `both`
**Severity.** `high`
**Source.** H. Abelson and G. J. Sussman, *Structure and Interpretation of Computer Programs*, [section 2.1](https://raw.githubusercontent.com/sarabander/sicp/master/html/2_002e1.xhtml), on abstraction barriers; [Rust API Guidelines, Future proofing](https://raw.githubusercontent.com/rust-lang/api-guidelines/master/src/future-proofing.md) (C-NEWTYPE-HIDE); [.NET Guidelines for Collections](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/guidelines-for-collections.md), which advises against implementation names such as LinkedList for collection abstractions; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md).

### O3 Exceptions appropriate to the abstraction (exception translation)
**Rule.** Report a failure in terms the caller of this level can understand. Translate a lower-level error where it crosses the barrier, and keep the original as the cause.
**Violation.** An operation lets through, or declares, an error type that belongs to a level or library its caller does not know: `SQLException` from `Members.find`, `KeyError` from `PriceList.price_of`, `HTTPError` from a currency converter. Stronger sign: a caller two levels up catches the low-level type. In a design: the error list of an operation names a lower part's error.
**Not a violation.** Programming errors and out-of-memory conditions, which should pass untouched. General errors with the same meaning at both levels, such as invalid argument or cancelled. An error passing between parts of one level. A single handler at the top that logs whatever arrives. A design that says nothing of errors: note the silence once, do not guess. Catching and rethrowing with nothing added is itself a fault, owned by C7.
**Fix.** Exception translation with exception chaining. Better still, prevent the error below or handle it there.
**Example.**
```
# bad
def price_of(self, item):
    return self._rows[item.code]["price"]      # caller sees KeyError
# good
def price_of(self, item):
    try: return self._rows[item.code]["price"]
    except KeyError as e: raise UnknownItem(item) from e
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), item 61; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (exceptions at the right level of abstraction); against wrapping at every border: M. Fowler, [Layering Principles](https://martinfowler.com/bliki/LayeringPrinciples.html).

### O4 One level of abstraction in an interface
**Rule.** All public operations of a type should serve one abstraction at one level.
**Violation.** Sort the public operations by what they speak of. The type mixes levels when at least one group speaks of the domain and at least one of the way it is kept or run: `add_employee`, `first_employee` beside `next_list_item`, `rebuild_index`, `set_buffer_size`. Quote one operation from each group. Common cause: a class that inherits from a container and so publishes all the container's operations.
**Not a violation.** One or two life-cycle operations, such as `close`. Conversion and standard protocol methods (`to_string`, equality, iteration). Tuning passed once at creation. Two unrelated jobs at the same level: that is a class with two responsibilities, owned by A4 and S4. Convenience operations built on the type's own operations.
**Fix.** Extract Class for the lower group, or hide it (Hide Method); Replace Superclass with Delegate when the group came by inheritance.
**Example.**
```
# bad
class Staff(LinkedList):       # add_node, next, resize are public too
    def hire(self, person): ...
# good
class Staff:
    def hire(self, person): ...
    def on_duty(self, day): ...
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (a consistent abstraction); McConnell's [Good Class Interfaces](https://www.oreilly.com/library/view/code-complete-2nd/0735619670/ch06s02.html) (search extract).

### O5 Single level of abstraction in an operation (Composed Method)
**Rule.** Let the steps of one operation sit at one level, one step below its name.
**Violation.** In the body or the listed steps, a call that names a whole domain action stands beside raw mechanics of a different matter: index arithmetic, string cutting, byte handling, building a query. Quote both steps. In a design: an operation's flow reads "approve the loan; split the line on commas; notify the member".
**Not a violation.** A body made wholly of low-level steps: that is one level. A guard at the top. Simple arithmetic or one built-in call in the domain's own terms, such as `total += line.amount`. A plain log line. Mechanics used only to build the arguments of the call beside them, on one line. A function whose stated job is a conversion, so text handling is its level. Do not demand a new function for every line: very small functions that can only be read together are also a fault (C17). Separate jobs, whatever their level: that is C15.
**Fix.** Extract Function on the low-level steps, named after what they achieve (Compose Method).
**Example.**
```
# bad
def close_day(self):
    self.settle_payments()
    line = f"{self.day:%Y%m%d}|{self.total:010d}\r\n"
    self.port.write(line.encode("cp1252"))
# good
def close_day(self):
    self.settle_payments()
    self.print_summary()
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** K. Beck's Composed Method and R. C. Martin's rule, through [Single Level of Abstraction Principle](https://raw.githubusercontent.com/LLM-Coding/Semantic-Anchors/main/docs/anchors/single-level-of-abstraction-principle.adoc); criticism: [One Level of Abstraction per Function](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_32.md); J. Ousterhout and R. C. Martin, [discussion](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md). R. McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Functions should only be one level of abstraction".

### O6 Different layer, different abstraction (no pass-through level)
**Rule.** A level must offer a different abstraction from the one below it. Remove a level that only repeats its neighbour.
**Violation.** Half or more of a part's public operations have the same meaning and nearly the same parameters as the operations they call, and the part adds no check, choice, translation or protection. Quote two or more matching pairs of signatures. This is the sign of too many levels. Another: a new field must be added, unchanged, to three or more levels to travel from top to bottom. In a design: a service whose operations mirror the store's one for one. For whole layers, a rule of thumb linked to the "architecture sinkhole" idea accepts about 20% of requests passing straight through.
**Not a violation.** One or two forwarding operations in a part that does real work, or added to avoid a message chain (S24). An adapter that translates a foreign interface. A decorator, proxy or facade that adds a behaviour or hides several parts. Several parts with the same signature because they are variants of one interface. A thin application layer that sets a transaction, a permission check or an order of steps. A thin entry point required by a framework. A forwarding operation that adds access control, caching, a transaction or a narrower interface. A layer boundary that the design states and uses. Being small.
**Fix.** Remove Middle Man; Inline Function; Inline Class; or move real work into the level so that its operations become simpler than those below.
**Example.**
```
# bad
class OrderManager:
    def find(self, id): return self.store.find(id)
    def save(self, order): self.store.save(order)
# good: callers use the store directly, or
class Orders:
    def reorder(self, id): ...   # finds, copies, re-prices, saves
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign) (new layer, new abstraction). The figure of one half is Fowler's for Middle Man, as reported in M. Jerzyk, [Middle Man](https://github.com/Luzkan/smells/blob/main/content/smells/middle-man.md), citing Fowler and Mäntylä. [Architecture Sinkhole](https://candost.blog/notes/45a/) for the 20% (search extract).

### O7 Work enters a level through its interface (no bypass)
**Rule.** Ask a level for work only through the operations it offers. Do not use a part inside it, and do not go around a level whose job includes the matter.
**Violation.** One of these. (a) A caller names a part that the level uses inside: `shop.warehouse._shelves`, a flow step that sends a message to an inner part, or a read straight from that level's own tables or files. (b) A caller does through a lower level what the level between them is there to do, so its rule or check is missed: a screen that writes to the orders table while `Orders` keeps the limits. Name the rule that is skipped. Going around a level the design declares closed also counts. (c) Inside one container, two contained parts command each other although the container is meant to coordinate them; quote calls in both directions.
**Not a violation.** Using a lower level directly for a service that the middle level does not cover, when no rule is skipped (a relaxed layered system). Using general tools at any level: numbers, text, clock, log. A design that openly marks a level as open. A read-only report that goes straight to storage and says so. Private member access inside code is owned by O15. Tests of a level's own parts. A module that names another module's private part, or a module that does not say what is public: that is A23.
**Fix.** Hide Delegate; move the missing operation onto the level's interface; let the container pass results between its parts.
**Example.**
```
# bad
class BookingPage:
    def cancel(self, id): db.execute("DELETE FROM bookings ...")
# good
class BookingPage:
    def cancel(self, id): self.bookings.cancel(id)   # keeps the 24-hour rule
```
**Applies to.** `both`
**Severity.** `high`
**Source.** H. Abelson and G. J. Sussman, *Structure and Interpretation of Computer Programs*, [section 2.1](https://raw.githubusercontent.com/sarabander/sicp/master/html/2_002e1.xhtml); A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract), on contained objects of one class not using each other; [Microsoft, Common web application architectures](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/common-web-application-architectures.md); on skipping: M. Fowler, [Layering Principles](https://martinfowler.com/bliki/LayeringPrinciples.html) and [Layered Application](https://msdn.microsoft.com/en-us/library/ff650258(v=pandp.10)) (search extract).

### O8 A lower level does not know the one above
**Rule.** A part must know what it contains or uses, and not who contains or uses it. Its text should make sense if its callers did not exist.
**Violation.** A lower part names an upper one: a field, parameter type, import or call back to the container; an operation or option named after one caller (`format_for_invoice_page`, `is_called_from_batch`). Quote the name. A general part has two or more operations named after one caller's feature, each used in one place, where one or two general operations would cover them all. A general mechanism (undo list, scheduler, queue) contains a branch or handler for each kind of thing it manages, and the kinds belong to other parts. In a text module, an operation such as `backspace(cursor)` is the same fault: it brings the user interface's concept down.
**Not a violation.** A callback, listener or interface that the lower part declares in its own terms and the upper part supplies. A child that holds its parent in a tree, when the parent link is part of the model and one side keeps it right. A result named after its content, not its user. Dependencies between modules and layers as such: the architecture rules own those; here the concern is the object's own words. Top-level parts such as screens and commands, which are specific by nature. A domain operation that enforces a business rule, even with one caller (`order.cancel()`). A driver or adapter that hides a special device behind a general interface. Cases where the general form would need many more parameters, or would force every caller to write loops. Functions the present work does not need: general means the interface, not extra features (S31). A core module that names a type of an outer layer: that is A12. A shared function that branches on its caller: that is S32.
**Fix.** Push the special part up into the caller and leave a general operation below; or pass a function or listener in; give a general mechanism one small interface that each kind implements in its own module; Change Bidirectional Association to Unidirectional.
**Example.**
```
# bad
class Text:
    def backspace(self, cursor): ...
    def delete_selection(self, selection): ...
# good
class Text:
    def delete(self, start, end): ...    # the editor maps keys to ranges
```
**Applies to.** `both`
**Severity.** `high`
**Source.** J. Ousterhout, *A Philosophy of Software Design*, 2nd ed., [official extract, ch. 6](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf), on pushing specialization upwards; A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract), on a contained class not knowing its container; M. Fowler, [Layering Principles](https://martinfowler.com/bliki/LayeringPrinciples.html); [import-linter, Layers contract](https://raw.githubusercontent.com/seddonym/import-linter/main/docs/contract_types/layers.md); D. L. Parnas on the loop-free "uses" relation (search extract). J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign), on general and special-purpose parts.

### O9 Leaky or false abstraction (state the honest limits)
**Rule.** Hide what callers need not know, and state in the interface what they must know. Never hide a fact that callers will have to find out.
**Violation.** One of these. (a) A false abstraction: to use the operation correctly the caller must look inside, and the interface does not say so. Name the fact: which items are removed, that the call goes over a network and may be lost, that a result is hours old, that the cost grows with the whole table. (b) Correct use differs by implementation, and callers branch on it. In a design: a remote or cached part is shown as if it were local and instant, and no failure or age is given.
**Not a violation.** In code, a failure returned as an ordinary value: that is C9. Leaks that cannot be removed and are stated: a timeout, a possible failure, a documented cost, a size limit. Spolsky's point is that every abstraction of any weight leaks somewhere, so the existence of a leak is not a finding. Ordinary speed differences nobody depends on. A missing remark on something the signature already shows.
**Fix.** Put the fact in the name, type or contract (`Unreachable` in the result, `as_of` beside a cached value), or absorb it below so that callers need not know.
**Example.**
```
# bad
stock.level(item) -> int           # copied nightly; nobody is told
# good
stock.last_known_level(item) -> Level(count, as_of)
```
**Applies to.** `both`
**Severity.** `high`
**Source.** J. Spolsky, [The Law of Leaky Abstractions](https://www.joelonsoftware.com/2002/11/11/the-law-of-leaky-abstractions/) (search extract); J. Ousterhout, *A Philosophy of Software Design*, 2nd ed., [official extract, ch. 6](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf), section 6.4, on false abstraction; [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), I.1.

## B. The interface of one object

### O10 Complete set of operations
**Rule.** Offer everything a user of the type needs to do its job with the type, including the opposite of an operation where users need one.
**Violation.** A caller finishes by hand what the type should offer: it reads the parts and computes, edits or undoes from outside. Or an operation has no opposite although the text or a caller needs it: `reserve` without `release`, `open` without `close`, `add` without `remove`. Quote the caller's need. A missing opposite alone, with no need shown, is not enough.
**Not a violation.** One-way facts: a paid invoice is not unpaid, an event log only grows. Resources released by the language's own scope. A small interface on purpose, when callers can do the rest through it in one plain call. An opposite that belongs to another object by design and is named there. A single function a caller builds from public operations.
**Fix.** Add the operation to the type (Move Function from the caller).
**Example.**
```
# bad
class Seats:
    def reserve(self, seat): ...
seats.taken.remove(seat)           # caller's own way to cancel
# good
class Seats:
    def reserve(self, seat): ...
    def release(self, seat): ...
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (services complete enough that others need not touch the data); on size: M. Fowler, [Minimal Interface](https://martinfowler.com/bliki/MinimalInterface.html) and [Humane Interface](https://martinfowler.com/bliki/HumaneInterface.html); B. Liskov and S. Zilles, *Programming with Abstract Data Types* (search extract).

### O11 Deep class (small interface, much behind it)
**Rule.** A type should hide more than it asks the caller to learn.
**Violation.** To get one ordinary result the caller must make three or more calls, pass on intermediate values, or choose internal settings, and all callers do it the same way. Quote the sequence. Or most public operations are as hard to call as the code inside them. (The count of three is a working limit for this file.)
**Not a violation.** Being small. A plain value or record. A builder with optional parts. Steps that callers combine in different ways. Options with a working default. A low-level type meant to be wrapped, when the wrapper exists. An order of calls that nothing enforces is O18 when the object is not yet valid, otherwise S23.
**Fix.** Pull the sequence down into one operation; give settings a default; merge shallow classes that are always used together (Inline Class).
**Example.**
```
# bad
raw = parser.read(path); tree = parser.build(raw, depth=4)
menu = parser.finish(tree)
# good
menu = Menu.load(path)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign); J. Ousterhout, *A Philosophy of Software Design*, 2nd ed., [official extract, ch. 6](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf). The opposing view is in J. Ousterhout and R. C. Martin, [discussion](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md).

### O12 Interface for each kind of client (Interface Segregation, no ambiguous interface)
**Rule.** Shape an interface around what one kind of caller needs. Name each service; do not hide the services behind one general entry.
**Violation.** One of these. (a) The interface has two or more kinds of caller, and each uses its own separate part of the operations. List the callers and the operations of each. (b) One general entry, such as `handle(action, data)`, `execute(command: str)` or `process(options: dict)`, stands for two or more services, so the interface does not tell which exist or what each needs.
**Not a violation.** One caller that uses only part of a small, coherent interface. A class with many operations that offers separate narrow interfaces to its callers. A message bus, plug-in host or framework hook that is general by nature and passes typed messages. A general operation with one meaning, such as `delete(start, end)`. An implementer that must leave operations empty is owned by O25. A reply from a remote service with more data than this client needs, if the client reads only its part and ignores the rest.
**Fix.** Extract Interface for each role; replace the general entry with named operations (Remove Flag Argument).
**Example.**
```
# bad
desk.handle("renew", {"id": 7, "days": 14})
# good
desk.renew(loan_id=7, days=14)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** M. Fowler, [Role Interface](https://martinfowler.com/bliki/RoleInterface.html); [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.135 and I.4; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (the interface makes obvious how to use the class). Garcia et al., [Toward a Catalogue of Architectural Bad Smells](https://jgarcia.ics.uci.edu/wp-content/uploads/10.1.1.183.9958.pdf), who call the general entry an ambiguous interface, and N. Medvidovic, [ISR Forum slides](https://isr.uci.edu/events/Research-Forum-2012/slides/Medvidovic-ISRForum.pdf) (search extracts).

## C. Encapsulation

### O13 Private data (no open or disguised fields)
**Rule.** Keep the data that must stay consistent private. Change it only through operations that mean something.
**Violation.** A type has a rule about its data, stated or enforced somewhere, and one of the fields under that rule can be set from outside: a public field, a protected field, or a setter that only assigns. Quote the rule and the open field. A getter and setter for every field counts the same as public fields. (Designite reports from the first public field; here the rule about the data must be shown too.)
**Not a violation.** A passive record whose fields may vary independently, with no rule: public fields are then right. Read-only fields. Constants. A setter that checks or keeps the rule. A plain attribute in Python that nothing writes from outside. A framework that needs setters, when that type is only used at the border. Members needed by a stated extension point. A public method that only the class itself uses: that is S22. A design that says nothing about visibility: do not guess.
**Fix.** Encapsulate Variable; Remove Setting Method; replace the setter with a named operation. Make protected data private and give subclasses methods.
**Example.**
```
# bad
class Account:
    balance = 0                    # rule: never below the limit
account.balance -= 500
# good
class Account:
    def withdraw(self, amount): ...   # checks the limit
```
**Applies to.** `both`
**Severity.** `high`
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.9, C.131, C.133, C.134; [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html), Access Control and Structs vs. Classes; [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.15; [Rust API Guidelines, Future proofing](https://raw.githubusercontent.com/rust-lang/api-guidelines/master/src/future-proofing.md) (C-STRUCT-PRIVATE); A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract). M. Jerzyk, [Indecent Exposure](https://github.com/Luzkan/smells/blob/main/content/smells/indecent-exposure.md), after Kerievsky; [DesigniteJava, encapsulation smells](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/EncapsulationSmellDetector.java).

### O14 Representation exposure (shared mutable parts)
**Rule.** Do not hand out, or keep, a reference to a mutable part that belongs to the object.
**Violation.** A getter returns the object's own list, map, array or other mutable part. Or a constructor or setter stores a mutable argument without copying it, and the object's rules depend on it. Quote the line. In a design: a result or field is a shared changeable collection, and the text says only the owner may change it.
**Not a violation.** A copy, a read-only view, an iterator that cannot change the source, or an immutable part. An object whose purpose is to share a part, such as a wrapper or a view. A collaborator passed in to be used, not owned, such as a store or a clock. Private helpers inside the type. A collection type that itself keeps the owner's rules on every change. A documented hand-over for speed.
**Fix.** Encapsulate Collection; defensive copy on the way in and on the way out; use an immutable type.
**Example.**
```
# bad
def lines(self): return self._lines
order.lines().append(line)         # the total is now wrong
# good
def lines(self): return tuple(self._lines)
def add(self, line): ...           # updates the total
```
**Applies to.** `both`
**Severity.** `high`
**Source.** J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), items 15 and 39; M. Fowler, [Encapsulated Collection](https://martinfowler.com/bliki/EncapsulatedCollection.html); [PMD Java best practices](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml): MethodReturnsInternalArray, ArrayIsStoredDirectly. SonarJava, [S2384](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2384.html); M. Jerzyk, [Indecent Exposure](https://github.com/Luzkan/smells/blob/main/content/smells/indecent-exposure.md); *97 Things Every Programmer Should Know*, [WET Dilutes Performance Bottlenecks](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_91/README.md), on exposed raw collections.

### O15 Access to another object's private member
**Rule.** Do not read, write or call a private or protected member of another object. If its interface lacks something, extend the interface.
**Violation.** `other._field`, `other._method()`, a name-mangled access, or reflection that opens a private member (`setAccessible(true)`, `getattr(x, "_y")`), where `other` is not the object itself or its parent (Pylint W0212). In a design: a step that relies on a part another object declares private, or on how it stores its data.
**Not a violation.** Another instance of the same class, inside that class. A subclass using a method meant for subclasses. A name with an underscore that is documented as public (`_asdict` and `_replace` on a Python named tuple). Special methods. Parts of one unit, such as a collection and its iterator, or nested classes. Access that the language's module or package rules permit on purpose, as in Go and Rust. A test that reads a private member: that is C36.
**Fix.** Move Function to the owner, or publish a narrow operation for the need. Do not simply make the field public.
**Example.**
```
# bad
if cart._items: cart._total = 0
# good
if not cart.is_empty(): cart.clear()
```
**Applies to.** `both`
**Severity.** `high`
**Source.** [Pylint messages](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), W0212 protected-access; J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), item 13; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md). Ruff, [private-member-access SLF001](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_self/rules/private_member_access.rs); SonarSource, [S3011](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3011.html); [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Designing for Inheritance"; [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.16.2; M. Jerzyk, [Insider Trading](https://github.com/Luzkan/smells/blob/main/content/smells/insider-trading.md).

### O16 Semantic encapsulation (rely on the contract, not on knowledge of the inside)
**Rule.** Use only what the interface promises. Do not write code that is right only because of how the other object works today.
**Violation.** The caller's code or the design's steps are correct only if you know the inside of the other object, and no public name or text promises it. Usual forms: a needed call is left out because another call happens to do it; a value is used after its owner was closed because the owner still keeps it; the order of a result is relied on but not promised; an object is cast to a type its interface does not mention. A comment such as "works because X already ..." is direct evidence. Quote the reliance and the missing promise.
**Not a violation.** Anything the name, type, documentation or tests of the used object promise. Two parts documented as one unit. Plain habits of the language. A guess by the reviewer: if you cannot point to the reliance, do not report.
**Fix.** State the promise in the interface and test it, or stop relying on it. Often the owner should do the omitted step itself.
**Example.**
```
# bad
menu.dishes()          # we skip menu.load(): dishes() loads today
first = queue.items()[0]       # "items" promises no order
# good
first = queue.next()   # promises the longest waiting
```
**Applies to.** `both`
**Severity.** `high`
**Source.** S. McConnell, *Code Complete*, on semantic interfaces, through [collected quotations](https://www.goodreads.com/work/quotes/8419-code-complete?page=3) (search extract); [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), I.1; J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign), on back-door leakage.

## D. Valid objects and contracts

### O17 Class invariant (the owner keeps its rules)
**Rule.** State what is always true of the object, and let every public operation leave it true, also when it fails.
**Violation.** The page states a rule that must always hold for an object, and one of these is true. (a) The rule is checked by callers, or by a separate `validate` that someone must remember, and not by the object. (b) At least one public operation, constructor or load path can change the data without the check. (c) An operation changes one of two dependent fields and can fail or return before the other. Quote the rule and the path that misses it.
**Not a violation.** A rule for one situation only, such as "complete enough to publish": that is contextual validation and belongs to that action. A temporary break inside a private operation. A rule over several objects, kept by a named owner. Checks at the user's form as well as in the object. Data still being typed in, held in a draft type.
**Fix.** Move the check into the type; replace the open path with a named operation; compute first and assign last; Replace Primitive with Object for a rule about one value.
**Example.**
```
# bad
if start < end: booking.start, booking.end = start, end
# good
class Booking:
    def move(self, start, end):
        if start >= end: raise EmptyStay(start, end)
        self._start, self._end = start, end
```
**Applies to.** `both`
**Severity.** `high`
**Source.** B. Meyer, *Applying "Design by Contract"* (search extract); [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.2, C.134, I.5; M. Fowler, [Contextual Validation](https://martinfowler.com/bliki/ContextualValidation.html); [.NET best practices for exceptions](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/exceptions/best-practices-for-exceptions.md), on restoring state.

### O18 Fully initialised object
**Rule.** An object is ready to use as soon as it exists. If it cannot be valid, creation fails.
**Violation.** A constructor leaves a needed part empty, and an `init`, `setup`, `load` or setter must follow. Or operations test whether the object is ready (`is_valid()`, `if self._db is None`). Or a needed attribute first appears outside the constructor (Pylint W0201). In a design: "after creating it, call ...".
**Not a violation.** A field that only carries data from one method to the next: that is C5. A builder that ends with a complete object. An optional part that is named as optional. A value computed on first use inside the object, unseen by callers. A resource with an explicit open and closed state that is part of its meaning, such as a connection. Objects a framework must create empty. Optional settings with safe defaults, set in any order. Languages or domains where creation cannot report failure, if the ready check is made at once. A complete object whose calls must come in a certain order, or that must be closed after use: that is S23.
**Fix.** Constructor Initialization; a factory function when creation needs work or can fail; pass the ready part in.
**Example.**
```
# bad
r = Report(); r.set_period(p); r.load(); r.print()
# good
Report(period, sales).print()
```
**Applies to.** `both`
**Severity.** `high`
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.41, C.42; M. Fowler, [Constructor Initialization](https://martinfowler.com/bliki/ConstructorInitialization.html); [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html), Doing Work in Constructors; [Pylint messages](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), W0201; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md). M. Jerzyk, [Required Setup or Teardown Code](https://github.com/Luzkan/smells/blob/main/content/smells/required-setup-or-teardown-code.md), after S. Smith; R. Nystrom, *Game Programming Patterns*, [Subclass Sandbox](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/subclass-sandbox.markdown), on a separate `init` call that will be forgotten.

### O19 Create an object through its factory
**Rule.** Where a type has a named place that creates it with a rule or a choice, create it only there.
**Violation.** A factory, builder or creating operation exists, or the design says who creates the object. Elsewhere the same type is built by hand, by its constructor, by copying fields or by changing a copy, and a rule, number, default or registration that the factory gives is missed. Quote both places and what is missed.
**Not a violation.** A factory that is only a convenience and adds no rule. The factory's own body and its parts. Loading a stored object by the one part responsible for storage. Tests that build a valid object directly. Simple values with no factory. Two constructors that both keep all rules.
**Fix.** Replace Constructor with Factory Function; make the constructor private or unmistakably internal.
**Example.**
```
# bad
invoice = Invoice(number=last + 1, order=order)   # Invoices.issue exists
# good
invoice = invoices.issue(order)    # gives the number, records it
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), items 1 and 4; [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.50; [.NET Constructor Design](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/constructor.md).

### O20 Preconditions and postconditions
**Rule.** Say what an operation needs from the caller and what it guarantees. Decide in one place who checks.
**Violation.** The page shows an input the operation does not support (an empty list, a negative count, a missing item, an already cancelled booking), and the interface neither excludes it by type, nor states it, nor checks it. Name the input and what happens to it. Or caller and operation each assume that the other checks. Or the stated guarantee and the described steps contradict each other.
**Not a violation.** Inputs the type already excludes. The object's own invariant, which need not be repeated for each operation. Unlikely conditions such as a full disk. A private helper whose only callers check. An error raised at once with a clear name: that is a checked precondition. A precondition that the first lines of a short body check, and that no caller got wrong. Units and surprising side effects left out of the documentation: that is C12 and C28.
**Fix.** Put the condition in a type (Replace Primitive with Object); else check it on entry; else state it. Give the empty case a defined result where one makes sense.
**Example.**
```
# bad
average_rating(reviews) -> float           # no reviews? divides by zero
# good
average_rating(reviews) -> float | None    # None when there are no reviews
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), I.5 to I.7; J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), item 38; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (assertions, assumptions in the interface); B. Meyer, *Applying "Design by Contract"* (search extract). J. Ousterhout and R. C. Martin, [discussion](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Comments".

## E. Behaviour with the data

### O21 Object as a bag of data (Anemic Domain Model, Data Class)
**Rule.** Give an object that has rules the operations that keep them. Do not leave it as fields that others read, judge and change.
**Violation.** Two things together. (1) The type has only fields, getters and setters; PMD's test is that under one third of its public interface does real work, with more than 3 public fields and accessors and low complexity. (2) Code or listed operations outside it check its state, compute from it or change it. Quote that outside place. Without (2) there is no finding. A countable form of (1) is a domain type with 0 methods and 5 or more fields (DesigniteJava's default for "Broken Modularization"). In a design: an entity listed with attributes only, while a `...Service`, a `...Manager` or a free function lists its rules and state changes.
**Not a violation.** Transfer objects, events, commands, requests and responses, settings, view models, query results and storage rows. Immutable records with functions in the same module, when each rule has one home. Plain create and edit screens with no rule beyond required fields. A design that openly chooses transaction scripts for simple logic. A child entity whose rules live in its aggregate root. Programs written as pure functions over immutable data, if each rule lives in one place.
**Fix.** Move Function into the type; then Encapsulate Variable and Remove Setting Method. Keep the service as a thin coordinator (A10).
**Example.**
```
# bad
class Loan: due: date; returned: bool
class LoanService:
    def is_overdue(self, loan, today): return not loan.returned and today > loan.due
# good
class Loan:
    def is_overdue(self, today): ...
```
**Applies to.** `both`
**Severity.** `high`
**Source.** M. Fowler, [Anemic Domain Model](https://martinfowler.com/bliki/AnemicDomainModel.html); [PMD Java design rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/design.xml): DataClass; A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract); for plain records: [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html), Structs vs. Classes. M. Fowler, [Getter Eradicator](https://martinfowler.com/bliki/GetterEradicator.html) and [Code Smell](https://martinfowler.com/bliki/CodeSmell.html); Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); T. Sharma, [DesigniteJava default thresholds](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/ThresholdsDTO.java); M. Jerzyk, [Fate over Action](https://github.com/Luzkan/smells/blob/main/content/smells/fate-over-action.md); PMD, [DataClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/DataClassRule.java); *97 Things Every Programmer Should Know*, [Encapsulate Behavior, not Just State](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_32/README.md); Percival and Gregory, *Architecture Patterns with Python*, [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc).

### O22 Tell, Don't Ask (Information Expert, Feature Envy)
**Rule.** Put a decision on the object that holds most of the data it needs. Tell that object what to do.
**Violation.** One operation reads two or more facts from one other object and decides or computes something about that object in its place. Writing the result back, or acting for the object, is the stronger form. Its own data plays little part. In a design: a method whose parameters or inputs are all fields of one other object, or a service operation whose steps only read and judge one object's data. Quote the reads and the decision. (Two follows Beck's rule of thumb, reported by Fowler: be wary when code calls more than one method on the same object. It is a sign, so the decision must be shown too. Lanza and Marinescu's detector for Feature Envy asks for more than a "few" foreign attributes, 2 to 5 as quoted in PMD's source, from few classes, and under one third own ones; PMD's notes call more than 3 per operation suspicious.)
**Not a violation.** Reading to show, print, map, serialise or store. Passing values on without deciding anything. A decision or a result that needs several objects and has no clear owner (A9). Behaviour kept apart from the data on purpose, by layering or by a pattern such as Strategy or Visitor. An object that takes another's data and transforms it to make its clients simpler. Moving storage or display onto the data owner: that is the wrong cure, and Larman names it as the case where Information Expert must give way, because it harms cohesion and coupling. Query methods as such; Fowler warns against removing every getter. If the owner has no behaviour at all, report O21 only.
**Fix.** Extract Function, then Move Function to the owner; replace the reads with one operation named after the intention.
**Example.**
```
# bad
if member.loans < member.limit and not member.blocked:
    member.loans += 1
# good
member.borrow(book)          # refuses when it may not
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** M. Fowler, [Tell Don't Ask](https://martinfowler.com/bliki/TellDontAsk.html) and [Getter Eradicator](https://martinfowler.com/bliki/GetterEradicator.html); A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract), on keeping data and behaviour in one place. M. Jerzyk, [Feature Envy](https://github.com/Luzkan/smells/blob/main/content/smells/feature-envy.md), after Fowler and Beck; PMD, [JavaMetrics](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/metrics/JavaMetrics.java) and [GodClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/GodClassRule.java); the one-third limit was seen only as a search extract; Tübingen University, [GRASP slides after Larman](https://handin-ps.informatik.uni-tuebingen.de/teaching/ss18/se/5_grasp.pdf) (search extract).

### O23 Type test instead of an operation
**Rule.** Call an operation on the object. Do not ask what kind it is and then act for it.
**Violation.** Code chooses behaviour by `isinstance`, a downcast, a class name or a `kind` field, among types the project owns. In a design: a caller takes the general type but its steps name the concrete ones. Quote the test and two of the kinds; the Designite detector also asks for 2 or more.
**Not a violation.** Tests on data that has just come from outside. Equality and conversion methods, exception handlers, serialisers. Matching over a closed set of plain data variants, checked for completeness, in one place. Types you cannot extend. An optional ability asked for through a small interface. When the same choice is repeated in several places, S10 owns it.
**Fix.** Replace Conditional with Polymorphism; Move Function into the types; Extract Superclass if no common type exists.
**Example.**
```
# bad
if isinstance(ticket, ChildTicket): price = 5
elif isinstance(ticket, AdultTicket): price = 10
# good
price = ticket.price()
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.146, C.153; J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), item 20; A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract), on case analysis of an object's type. Suryanarayana, Samarthyam and Sharma's design smells as implemented in DesigniteJava, [hierarchy](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/HierarchySmellDetector.java) and [encapsulation](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/EncapsulationSmellDetector.java) detectors.

## F. Containment, inheritance, substitution

### O24 Composition over inheritance (is-a or has-a)
**Rule.** Inherit only when the child is a kind of the parent for every user of the parent. Otherwise hold the other object as a field.
**Violation.** One of these. (a) "Every X is a Y" is false in the domain's words, or true only with an exception. (b) The child extends a concrete class only to use its code or its storage, and callers never use it as the parent. (c) The child publishes inherited operations that break its own rule, such as a stack that lets callers insert in the middle. Say the sentence and quote the operation.
**Not a violation.** Implementing an interface. A framework base class that must be extended. An abstract parent written for this purpose, with real children used through it. Exceptions and other types whose language expects a parent. A mixin that adds one independent ability. Private inheritance in C++ that needs a protected member.
**Fix.** Replace Superclass with Delegate; Replace Subclass with Delegate; Extract Interface if the callers need a common type.
**Example.**
```
# bad
class Playlist(list): ...          # callers can sort(), clear(), *= 2
# good
class Playlist:
    def __init__(self): self._songs = []
    def add(self, song): ...
```
**Applies to.** `both`
**Severity.** `high`
**Source.** J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), item 16; [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html), Inheritance; [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.120, C.129; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (inheritance only for is-a); A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract). M. Jerzyk, [Refused Bequest](https://github.com/Luzkan/smells/blob/main/content/smells/refused-bequest.md), on inheriting only to borrow code.

### O25 Liskov Substitution Principle (and Refused Bequest)
**Rule.** Every subtype keeps the whole promise of its parent or interface. A user never needs to know which one it holds.
**Violation.** A subtype refuses input the parent accepts, gives less than the parent promises, breaks a rule the parent keeps, changes what the parent calls unchangeable, or answers an inherited operation with an empty body or "not supported". Tool signs: the number of required arguments differs from the parent (Pylint W0221) or is higher (Sonar S2638); an override with an empty body or only an error (Designite). In a design: "X is a Y, except it cannot ...".
**Not a violation.** An operation the parent itself declares optional, or a hook with a documented empty default. Implementing an abstract operation, or an abstract base that raises "not implemented" in its own. Matching over a closed set of data variants, which is not substitution. A child that inherits only to borrow code: that is O24. Different speed or cost. Test doubles that keep the contract. Leaving inherited code unused while still honouring the interface, which Fowler treats as weak. A difference in result that the parent's promise allows.
**Fix.** Split the interface (O12); weaken the parent's promise openly; Push Down Method; Push Down Field; Replace Subclass or Superclass with Delegate.
**Example.**
```
# bad
class ReadOnlyAccount(Account):
    def withdraw(self, amount): raise NotSupported()
# good
class Account:              def balance(self): ...
class OpenAccount(Account): def withdraw(self, amount): ...
```
**Applies to.** `both`
**Severity.** `high`
**Source.** B. Liskov and J. Wing, [A Behavioral Notion of Subtyping](https://www.cs.columbia.edu/~wing/publications/LiskovWing94.pdf) (search extract); [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.120; [Pylint messages](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), W0221; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md). [Liskov substitution principle](https://en.wikipedia.org/wiki/Liskov_substitution_principle) (search extract); M. Jerzyk, [Refused Bequest](https://github.com/Luzkan/smells/blob/main/content/smells/refused-bequest.md), citing Fowler and Mäntylä; [DesigniteJava, hierarchy smells](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/HierarchySmellDetector.java); Sonar, [S2638](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S2638.html).

### O26 Parent ignorant of its children, shallow tree
**Rule.** A parent must not know its subclasses. Keep the chain of the project's own ancestors short.
**Violation.** The parent names, imports, creates or tests for one of its subclasses. Or the chain of project ancestors is longer than 5 (SonarJava's limit; Pylint's is 7, Designite's 6). Count only classes of this project. Quote the name or list the chain.
**Not a violation.** A closed set of variants declared together. A factory standing beside the hierarchy. Ancestors from the language or a framework. Calling an abstract operation that children fill in. Two or three levels with a clear meaning each.
**Fix.** Replace Conditional with Polymorphism; move creation to a factory; Collapse Hierarchy; Replace Superclass with Delegate.
**Example.**
```
# bad
class Parcel:
    def fee(self): return 9 if isinstance(self, ExpressParcel) else 4
# good
class Parcel:        def fee(self): return 4
class ExpressParcel(Parcel): def fee(self): return 9
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract), on base classes not knowing derived ones; [Pylint messages](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), R0901; S. McConnell, *Code Complete*, 2nd ed., [checklists as transcribed by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md) (fairly shallow trees). M. Jerzyk, [Base Class depends on Subclass](https://github.com/Luzkan/smells/blob/main/content/smells/base-class-depends-on-subclass.md), after R. Martin; SonarJava, [S110](https://github.com/SonarSource/sonar-java/blob/master/java-checks/src/main/java/org/sonar/java/checks/DepthOfInheritanceTreeCheck.java); [Designite thresholds](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/ThresholdsDTO.java).

### O27 Design for inheritance (overridable self-calls)
**Rule.** A class meant to be extended must say which operations children may replace, and must work when they do. A constructor must not call them.
**Violation.** One of these. (a) A constructor calls an operation that a subclass overrides or may override. (b) The parent works only if each child remembers to call the parent's version first or last, and nothing says or enforces it (Call Super). (c) A child's correctness depends on which of its own operations the parent happens to call. Quote both sides.
**Not a violation.** A final or private operation called from a constructor. A documented hook in a template method. Calling the parent's constructor, which languages expect. Cooperative chains of Python's `super()` that the design explains. A class that is merely not marked final: that is a matter of taste and must not be reported.
**Fix.** Template Method with a separate hook; a factory for work after construction; mark the operation final; Replace Subclass with Delegate.
**Example.**
```
# bad
class Screen:
    def __init__(self): self.draw()       # child's fields not set yet
# good
class Screen:
    def show(self): self.prepare(); self.draw_content()   # draw_content is the hook
```
**Applies to.** `code`
**Severity.** `medium`
**Source.** J. Bloch, *Effective Java*, 2nd ed., through [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md), item 17; [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.82; [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html), Doing Work in Constructors; M. Fowler, [Call Super](https://martinfowler.com/bliki/CallSuper.html) and [Designed Inheritance](https://martinfowler.com/bliki/DesignedInheritance.html).

## G. When a type is worth making

### O28 Operation turned into a class (irrelevant and agent classes)
**Rule.** Make a class when it keeps state, protects a rule, hides something, or stands for a real variant. Otherwise use a function or give the work to the class that owns the data.
**Violation.** One of these. (a) A class whose only content is one operation with the same verb as its name (`PriceCalculator.calculate`), with no kept state, and whose inputs belong to one other type. (b) A class with no stated duty. (c) A class that wraps one plain value and adds no rule, unit, format or distinct meaning. Pylint's hint is fewer than 2 public methods; never report on that number alone.
**Not a violation.** A stateless service whose rule spans several objects (A9). A made-up helper class with a real, cohesive job (Larman's Pure Fabrication). A go-between that only passes calls on: that is O6. A strategy, handler or command with two or more variants, or whose shape a framework requires. An adapter that hides a technology. A value type that adds validation, a unit or arithmetic, or that prevents mixing, such as `CustomerId` against `OrderId`, even with no methods. A plain function. A record of a few related values.
**Fix.** Move Function to the owner and Inline Class; or turn the class into a function.
**Example.**
```
# bad
class OverdueChecker:
    def check(self, loan, today): ...
# good
loan.is_overdue(today)
```
**Applies to.** `both`
**Severity.** `low`
**Source.** A. Riel, *Object-Oriented Design Heuristics*, [list of the 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract), on operations turned into classes and irrelevant agent classes; [Pylint messages](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), R0903; for distinct types: [Rust API Guidelines, Type safety](https://raw.githubusercontent.com/rust-lang/api-guidelines/master/src/type-safety.md) (C-NEWTYPE); [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), C.4. Rose-Hulman, [domain model slides after Larman](https://www.rose-hulman.edu/class/csse/csse374-201020-01/SlidePDFs/session03.pdf) (search extract); Percival and Gregory, *Architecture Patterns with Python*, [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc), and R. Nystrom, *Game Programming Patterns*, [Singleton](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/singleton.markdown), on manager and builder classes that are better as functions or as behaviour of the class they look after.

### O29 Interface for its own sake (Interface Implementation Pair)
**Rule.** Introduce an interface, abstract parent or extension point for a named need: a second implementation, a barrier to something outside, a broken cycle, or callers that need only a part.
**Violation.** An interface or abstract class copies the public operations of its only implementation, has the same name with a prefix or suffix (`ICustomer`, `CustomerImpl`), and no reason is stated or visible. Check for a second implementation, a test double, an outside system and a broken cycle before reporting. Or a plug-in point, base class or generic parameter has one user, where the second is absent or only planned for later work.
**Not a violation.** An interface to storage, network, clock or a vendor, even with one real implementation, since a test double is the second. An interface published for other teams. An interface owned by the caller, shaped to its need. A language where an interface is the normal way to hide the inside. A second variant that is being written in the present work. An interface that breaks a cycle (A15) or inverts a link (A13). A published framework or library whose users need the hook. Something not visible in the part you were given; ask, do not report.
**Fix.** Collapse Hierarchy, or inline the interface into the class. Extract Interface when the second case arrives.
**Example.**
```
# bad
interface IReceiptFormatter { format(order) }     # one class, one caller
class ReceiptFormatter implements IReceiptFormatter
# good
class ReceiptFormatter { format(order) }
```
**Applies to.** `both`
**Severity.** `low`
**Source.** M. Fowler, [Interface Implementation Pair](https://martinfowler.com/bliki/InterfaceImplementationPair.html); [.NET, Abstractions](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/abstractions-abstract-types-and-interfaces.md) (no abstraction untested by several implementations); [PMD Java best practices](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml): AbstractClassWithoutAbstractMethod. M. Fowler, [Yagni](https://martinfowler.com/bliki/Yagni.html), [Role Interface](https://martinfowler.com/bliki/RoleInterface.html) and [Header Interface](https://martinfowler.com/bliki/HeaderInterface.html), his name for an interface that copies one class's public methods; ABP, [Domain service best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/domain-services.md); M. Jerzyk, [Speculative Generality](https://github.com/Luzkan/smells/blob/main/content/smells/speculative-generality.md); M. Seemann, [Interfaces are not abstractions](https://blog.ploeh.dk/2010/12/02/Interfacesarenotabstractions) and [Towards better abstractions](https://blog.ploeh.dk/2010/12/03/Towardsbetterabstractions/) (search extracts).

## Where the sources disagree

- **May a level be skipped?** Strict layering lets a level call only the next one down; relaxed layering lets it call any lower one, for speed and less code, at the
  price of weaker isolation. Fowler's workshop vote on "prefer adjacent layers" was split 4 to 4, and on "only adjacent layers" 2 to 3. Parnas's "uses" relation forbids loops, not skipping.
  Onion and clean architecture fix only the direction of links (A12). Side taken: skipping is a fault only when the skipped level holds a rule or a secret that is then missed, or the design calls it closed (O7).
- **Translate errors at each level?** Bloch and the *Code Complete* checklist want errors at the level of the abstraction. The same workshop voted 0 to 15 against rethrowing at every
  layer border, and Bloch also warns against overuse. Side taken: translate where the caller would otherwise need to know a lower level, not by routine (O3).
- **What is "one level" in a function?** Martin and Beck give the rule. Critics answer that the author chooses the abstraction, so the same body can be read as one level or three; Ousterhout warns that very
  small functions become entangled. Side taken: report only two quoted steps on clearly different matters (O5).
- **Are leaks faults?** Spolsky holds that every abstraction of any weight leaks. Ousterhout calls hiding needed information a fault. These agree on the cure: a leak is a fault when it is not stated (O9).
- **Public fields.** Riel, Bloch and *Code Complete* want all data private. The C++ Core Guidelines and both Google guides accept public fields for passive data without rules; the Core Guidelines
  and Google's Python guide also tell you to avoid trivial getter and setter pairs. Side taken: the second, wider in current guides; the presence of a rule decides (O13).
- **Copy or live view.** Bloch copies. Fowler prefers a read-only view, then a copy. The .NET guidelines want properties to return live, controlled collections and no snapshots. Side taken: any of these, as long as outsiders cannot change the
  owner's data unseen (O14).
- **Small or rich interface.** Minimal and humane interfaces both have good arguments, and Fowler leans to the humane. Side taken: number of operations is never a finding by itself (O4, O10).
- **Many small classes or few deep ones.** Martin divides more readily; Ousterhout warns against many shallow classes. Their published exchange is mostly about methods. Side taken, for types and whole modules alike: judge what the caller must learn against what is hidden, not size (O11, A5).
- **Getters.** Tell-Don't-Ask read strictly bans them. Fowler does not use it himself and finds that reading troubling, because objects may well work together by giving information; he prefers keeping data and behaviour together. Side taken: reading a value is fine, deciding for its owner is a fault (O22).
- **Is a data class wrong in itself?** Fowler calls data-only domain objects an anti-pattern, and a class of only fields and accessors almost always a sign of trouble. Microsoft says it depends: for simple data entry they are fine. Jerzyk argues that immutable records and transfer objects are sound, and that the fault is behaviour kept elsewhere. Side taken: both the bare data and a misplaced rule are needed (O21).
- **Open or designed inheritance.** Bloch wants a class designed for extension or closed. Fowler leans to leaving it open, and .NET says not to seal without good reason. Side taken: only a real break is reported (O27).
- **Is a valid state always required?** Most sources want validity from creation. Google's C++ guide accepts an `Init()` where exceptions are banned. The .NET guidelines let properties be set in any order through a temporarily invalid state.
  Side taken: validity from creation, with these as listed exceptions (O18).
- **An interface with one implementation.** Paired interfaces give full substitution, and some defend them for testing and decoupling. Fowler and .NET ask for real cases first, and Seemann reads a lone implementation as a sign of a weak abstraction. Side taken: fine at a border to the outside, doubtful inside (O29).

## Sources

### Opened, whole or in the parts used
- H. Abelson, G. J. Sussman, J. Sussman, *Structure and Interpretation of Computer Programs*, 2nd ed., free HTML edition: [chapter 2](https://raw.githubusercontent.com/sarabander/sicp/master/html/Chapter-2.xhtml), [2.1](https://raw.githubusercontent.com/sarabander/sicp/master/html/2_002e1.xhtml), [2.2](https://raw.githubusercontent.com/sarabander/sicp/master/html/2_002e2.xhtml), [2.4](https://raw.githubusercontent.com/sarabander/sicp/master/html/2_002e4.xhtml), [1.1](https://raw.githubusercontent.com/sarabander/sicp/master/html/1_002e1.xhtml).
- J. Ousterhout, *A Philosophy of Software Design*, 2nd ed., [author's extract](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf): chapters 6 and 21 and parts of 9 and 12. [CS 190 lecture notes, Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign).
- J. Ousterhout and R. C. Martin, [A Philosophy of Software Design vs Clean Code](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md).
- S. McConnell, *Code Complete*, 2nd ed.: only the [checklists and key points, copied by a reader](https://raw.githubusercontent.com/nishantsbi/notes/master/%5Bbook%5D%20code_complete.md). The chapters themselves were not opened.
- J. Bloch, *Effective Java*, 2nd ed.: only [H. Matilla's summary](https://raw.githubusercontent.com/HugoMatilla/Effective-JAVA-Summary/master/README.md).
- [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md); [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html); [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md).
- .NET Framework design guidelines, from Cwalina and Abrams: [constructors](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/constructor.md), [properties](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/property.md), [collections](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/guidelines-for-collections.md), [abstractions](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/abstractions-abstract-types-and-interfaces.md), [sealing](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/design-guidelines/sealing.md). Also [best practices for exceptions](https://raw.githubusercontent.com/dotnet/docs/main/docs/standard/exceptions/best-practices-for-exceptions.md) and [common web application architectures](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/common-web-application-architectures.md).
- Rust API Guidelines: [type safety](https://raw.githubusercontent.com/rust-lang/api-guidelines/master/src/type-safety.md), [future proofing](https://raw.githubusercontent.com/rust-lang/api-guidelines/master/src/future-proofing.md).
- M. Fowler: [Layering Principles](https://martinfowler.com/bliki/LayeringPrinciples.html), [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html), [Tell Don't Ask](https://martinfowler.com/bliki/TellDontAsk.html), [Getter Eradicator](https://martinfowler.com/bliki/GetterEradicator.html), [Anemic Domain Model](https://martinfowler.com/bliki/AnemicDomainModel.html), [Encapsulated Collection](https://martinfowler.com/bliki/EncapsulatedCollection.html), [Constructor Initialization](https://martinfowler.com/bliki/ConstructorInitialization.html), [Contextual Validation](https://martinfowler.com/bliki/ContextualValidation.html), [Call Super](https://martinfowler.com/bliki/CallSuper.html), [Designed Inheritance](https://martinfowler.com/bliki/DesignedInheritance.html), [Minimal Interface](https://martinfowler.com/bliki/MinimalInterface.html), [Humane Interface](https://martinfowler.com/bliki/HumaneInterface.html), [Interface Implementation Pair](https://martinfowler.com/bliki/InterfaceImplementationPair.html), [Role Interface](https://martinfowler.com/bliki/RoleInterface.html), [Header Interface](https://martinfowler.com/bliki/HeaderInterface.html), [Yagni](https://martinfowler.com/bliki/Yagni.html), [Code Smell](https://martinfowler.com/bliki/CodeSmell.html). The names in the "Fix" lines follow the second edition of *Refactoring*, by his [list of changes](https://martinfowler.com/articles/refactoring-2nd-changes.html); Extract Interface, Hide Method and Change Bidirectional Association to Unidirectional are names from the first.
- On one level per function: [Single Level of Abstraction Principle](https://raw.githubusercontent.com/LLM-Coding/Semantic-Anchors/main/docs/anchors/single-level-of-abstraction-principle.adoc) and [a critique](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_32.md).
- Tools: PMD's [design](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/design.xml) and [best practices](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml) rules; Pylint's [message list](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst); [import-linter layers contract](https://raw.githubusercontent.com/seddonym/import-linter/main/docs/contract_types/layers.md); [ArchUnit library API](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc).
- More tools: PMD's [DataClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/DataClassRule.java), [GodClassRule](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/GodClassRule.java) and [JavaMetrics](https://github.com/pmd/pmd/blob/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/metrics/JavaMetrics.java); T. Sharma, DesigniteJava, [encapsulation](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/EncapsulationSmellDetector.java) and [hierarchy](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/designSmells/HierarchySmellDetector.java) detectors and [thresholds](https://github.com/tushartushar/DesigniteJava/blob/master/src/Designite/smells/ThresholdsDTO.java); SonarSource, [S110](https://github.com/SonarSource/sonar-java/blob/master/java-checks/src/main/java/org/sonar/java/checks/DepthOfInheritanceTreeCheck.java), [S2384](https://github.com/SonarSource/sonar-java/blob/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2384.html), [S2638](https://github.com/SonarSource/sonar-python/blob/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S2638.html) and [S3011](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3011.html); Ruff, [SLF001](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_self/rules/private_member_access.rs). [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst).
- M. Jerzyk, *Code Smells Catalog*, [articles](https://github.com/Luzkan/smells/tree/main/content/smells). It cites the primary book for each smell; Fowler and Beck on smells, Mäntylä, Kerievsky and S. Smith are reported here through it.
- Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); ABP, [Domain service best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/domain-services.md); R. McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md).
- H. Percival and B. Gregory, *Architecture Patterns with Python*: [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc), [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc). R. Nystrom, *Game Programming Patterns*: [Singleton](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/singleton.markdown), [Subclass Sandbox](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/subclass-sandbox.markdown).
- *97 Things Every Programmer Should Know*, edited by K. Henney: [Encapsulate Behavior, not Just State](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_32/README.md), [WET Dilutes Performance Bottlenecks](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_91/README.md).

### Seen only as search extracts (the site could not be opened)
- S. McConnell, *Code Complete*: publisher's free excerpt of [Design in Construction](https://www.microsoftpressstore.com/articles/article.aspx?p=2222451&seqNum=3); [Good Class Interfaces](https://www.oreilly.com/library/view/code-complete-2nd/0735619670/ch06s02.html); [quotations](https://www.goodreads.com/work/quotes/8419-code-complete?page=3).
- A. Riel, *Object-Oriented Design Heuristics*: [list of 60](https://scg.unibe.ch/teaching/ese/60-design-heuristics).
- E. W. Dijkstra, *The Structure of the "THE"-Multiprogramming System*. D. L. Parnas, *Designing Software for Ease of Extension and Contraction*, through [a summary](https://blog.acolyer.org/2016/10/31/designing-software-for-ease-of-extension-and-contraction/).
- J. Spolsky, [The Law of Leaky Abstractions](https://www.joelonsoftware.com/2002/11/11/the-law-of-leaky-abstractions/).
- B. Meyer, *Applying "Design by Contract"*. B. Liskov and S. Zilles, *Programming with Abstract Data Types*. B. Liskov and J. Wing, [A Behavioral Notion of Subtyping](https://www.cs.columbia.edu/~wing/publications/LiskovWing94.pdf).
- F. Buschmann and others, the Layers pattern, through [Microsoft's Layered Application](https://msdn.microsoft.com/en-us/library/ff650258(v=pandp.10)) and course slides.
- C. Larman's GRASP and domain model, through [Tübingen slides](https://handin-ps.informatik.uni-tuebingen.de/teaching/ss18/se/5_grasp.pdf) and [Rose-Hulman slides](https://www.rose-hulman.edu/class/csse/csse374-201020-01/SlidePDFs/session03.pdf).
- Garcia and others, [Toward a Catalogue of Architectural Bad Smells](https://jgarcia.ics.uci.edu/wp-content/uploads/10.1.1.183.9958.pdf); N. Medvidovic, [ISR Forum slides](https://isr.uci.edu/events/Research-Forum-2012/slides/Medvidovic-ISRForum.pdf); [Architecture Sinkhole](https://candost.blog/notes/45a/); [Liskov substitution principle](https://en.wikipedia.org/wiki/Liskov_substitution_principle).
- M. Seemann, [Interfaces are not abstractions](https://blog.ploeh.dk/2010/12/02/Interfacesarenotabstractions) and [Towards better abstractions](https://blog.ploeh.dk/2010/12/03/Towardsbetterabstractions/).

### Known, not opened
- D. L. Parnas, *On the Criteria To Be Used in Decomposing Systems into Modules* (known here through Ousterhout's notes). B. Meyer, *Object-Oriented Software Construction*. K. Beck, *Smalltalk Best Practice Patterns*. R. C. Martin, *Clean Code*. M. Lanza and R. Marinescu, *Object-Oriented Metrics in Practice* (known through PMD). G. Suryanarayana, G. Samarthyam and T. Sharma, *Refactoring for Software Design Smells* (known through DesigniteJava). M. Fowler with K. Beck, *Refactoring*. MIT 6.031 readings on abstract data types and representation invariants.
