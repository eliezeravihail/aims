# Clean code inside a file: rules to check

These rules cover what a reader meets inside one file or one signature: state and side effects, errors, names, functions, conditions, calls to other systems, comments, variables, numbers and tests. They hold for any mainstream language, the language's own convention wins where a rule says so, and generated or third-party code is not checked.

Neighbours. The O rules (`rules-objects.md`) own how one object is built and used: private access, levels of abstraction inside an operation, preconditions, object creation. The S rules (`rules-code-smells.md`) own signs of decay across classes. The A rules (`rules-clean-architecture.md`) own modules, layers and aggregates. If you hold both files and a rule here and an O rule fit the same fault, report the O rule only, unless it names another owner.

The number C2 is retired and is not used again.

## Side effects and state

### C1 Hidden side effect (command-query separation)
**Rule.** A function that answers a question must not change state that its caller can observe. A function that changes state must say so in its name, or at least in its interface comment.
**Violation.** The name reads as a query (`get`, `is`, `has`, `find`, `check`, `calculate`, `validate`, a bare noun) and the body or description also writes a field, an argument, a global, a file, a database or a session, or sends a message. Quote the name and the write.
**Not a violation.** A cache or lazy load the caller cannot observe. Logging and metrics. A command that also returns its result, such as the new id, the saved object or a success flag. Well-known idioms whose name states both parts: `pop`, `next`, `get_or_create`.
**Fix.** Separate Query from Modifier. If the two must stay together, rename the function so both effects show.
**Example.**
```python
# bad
def is_available(book):
    book.last_checked = now()
    return book.copies > 0
# good
def is_available(book):
    return book.copies > 0
def record_check(book):
    book.last_checked = now()
```
**Applies to.** both
**Severity.** high
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md) (both object to a write hidden behind an `is...` name). bugzmanov, [critique of Clean Code, "Have No Side Effects"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_36.md). McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Avoid Side Effects". M. Fowler, [Command Query Separation](https://martinfowler.com/bliki/CommandQuerySeparation.html).

### C3 Shared mutable state
**Rule.** Do not keep mutable data in a global, module-level or static variable, and do not let calls share a mutable default value. Pass the data in, or hold it in an object with a clear owner.
**Violation.** A `global` statement that assigns. A non-constant static field written by methods. A module-level list or map changed at run time. In Python, a default argument of `[]`, `{}`, `set()` or another mutable object. In a design: data that several objects change and none owns.
**Not a violation.** Constants and immutable values. A module logger. A default of `None` replaced inside the function. A rare, private, documented global reached only through functions, such as a process-wide cache.
**Fix.** Pass the value as a parameter and return the new one, or move it into an object created by the caller (Encapsulate Variable as a first step).
**Example.**
```python
# bad
def add_item(item, basket=[]):
    basket.append(item)
    return basket
# good
def add_item(item, basket=()):
    return [*basket, item]
```
**Applies to.** both
**Severity.** high
**Source.** [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 2.5 and 2.12. [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), I.2. Ruff, [mutable-argument-default B006](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_bugbear/rules/mutable_argument_default.rs) and [global-statement PLW0603](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/pylint/rules/global_statement.rs).

### C4 Output argument
**Rule.** Give results back through the return value, not by filling in or altering an argument.
**Violation.** A function returns nothing, or returns something else, and the caller reads its result out of an argument it passed (`fill(result)`). A function appends to, sorts or sets fields on an argument, and neither name nor comment says so.
**Not a violation.** A function whose stated job is to change that object: `sort_in_place(items)`, `apply_discount(order)`, `render(canvas)`. Methods changing their own object. Buffers passed for measured performance, and languages where this is the convention (C).
**Fix.** Return Modified Value. For several results, return one named record.
**Example.**
```python
# bad
def split_name(full, parts):
    parts["first"], parts["last"] = full.split(" ", 1)
# good
def split_name(full):
    first, last = full.split(" ", 1)
    return Name(first, last)
```
**Applies to.** both
**Severity.** medium
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), F.20 and F.21. [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Inputs and Outputs". [ESLint no-param-reassign](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-param-reassign.md).

### C5 Data passed through fields
**Rule.** Do not hand data from one method to the next by storing it in a field. Use parameters and return values.
**Violation.** A field that one method sets only so that a later method of the same call can read it. A class whose private methods all return nothing and take no arguments but must run in one order. The sign: swapping two calls breaks the result and nothing in the signatures shows it.
**Not a violation.** A field that is empty in some states of the object: that is S17. Real state that outlives the call. Builders, parsers and iterators, whose progress is their state. An enforced order, where calling too early raises a clear error.
**Fix.** Turn the field into a parameter and a return value.
**Example.**
```python
# bad
def total(self):
    self._load_lines()
    self._add_tax()
    return self._total
# good
def total(self):
    lines = self._load_lines()
    return add_tax(sum_of(lines))
```
**Applies to.** both
**Severity.** medium
**Source.** bugzmanov, [critique of Clean Code, "Function Arguments"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_35.md) and [critique of Clean Code, "Have No Side Effects"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_36.md). The opposite advice comes from Clean Code: see "Where the sources disagree".

## Errors

### C6 Swallowed error
**Rule.** Every caught or returned error is handled, passed on, or ignored on purpose with the reason written down.
**Violation.** An empty catch block, `except: pass`, or a catch that only returns a normal-looking value. An error result assigned to `_` or not read. A `return`, `break` or `continue` inside `finally`, which discards the error in flight.
**Not a violation.** A narrow catch with a comment that says why nothing needs doing. A variable named `ignored` or `expected` where the tools accept that. Code whose result fully expresses the failure, such as `except KeyError: return None` in a function documented to return nothing when absent.
**Fix.** Let it propagate, or handle it and report it. If it is truly harmless, narrow the type and state the reason.
**Example.**
```python
# bad
try:
    charge(card, order.total)
except Exception:
    pass
# good
try:
    charge(card, order.total)
except CardDeclined as error:
    order.mark_unpaid(reason=error.reason)
```
**Applies to.** both (in a design: a named failure with no stated outcome)
**Severity.** high
**Source.** [PEP 20](https://raw.githubusercontent.com/python/peps/main/peps/pep-0020.rst). [Google Java Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/javaguide.md), 6.2. [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "Handle errors". PMD, [PMD error-prone rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/errorprone.xml), EmptyCatchBlock and ReturnFromFinallyBlock. [Ruff try-except-pass S110](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_bandit/rules/try_except_pass.rs).

### C7 Catch only what you can handle
**Rule.** Catch the specific errors this code knows how to deal with, around the few lines that raise them. Let the rest pass.
**Violation.** A bare `except:`, or a catch of `Exception`, `Throwable` or `Error`, in ordinary code. A `try` whose body holds lines that can raise the same error for another reason. A catch block that only rethrows. An error logged and then rethrown at the same level, with nothing added.
**Not a violation.** A broad catch at a boundary that must survive: main loop, request handler, worker thread, plug-in host, as long as it records the error. A broad catch that cleans up and rethrows.
**Fix.** Name the exception type. Shrink the `try` body and move the rest after it or into `else`. Delete a catch that adds nothing.
**Example.**
```python
# bad
try:
    seat = seats[number]
    notify(seat.owner)
except Exception:
    return seat_not_found(number)
# good
try:
    seat = seats[number]
except KeyError:
    return seat_not_found(number)
notify(seat.owner)
```
**Applies to.** code
**Severity.** high for a broad catch that hides the error, medium for a wide `try`, low for a double log
**Source.** [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Programming Recommendations". [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 2.4.4. [Ruff blind-except BLE001](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_blind_except/rules/blind_except.rs). Pylint, [Pylint checker features](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), W0718 and W0706. [Sonar S2139](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2139.html). [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), E.17.

### C8 Uninformative error
**Rule.** Raise a specific error type, with a message that says what went wrong and with which value, and keep the original cause.
**Violation.** `raise Exception(...)` or `throw new RuntimeException(...)`. No message, or a message such as "error" or "invalid input" with no value. Inside a catch block, a new error raised without the caught one attached. A Python `assert` used to check a caller's input: assertions can be switched off. A refusal by a business rule raised with the same type as a technical failure or a programming error, where a caller has to tell them apart. Quote both raises, or the caller that reads the message text to decide.
**Not a violation.** Standard specific types such as `ValueError` or `IllegalArgumentException`. Hiding the cause on purpose (`from None`) when the message carries the details. Leaving out secrets or personal data. `assert` in tests, or for internal facts the code does not depend on.
**Fix.** Use a fitting standard type, or define one when callers need to tell it apart. Chain the cause (`raise X from error`, `new X(message, error)`).
**Example.**
```python
# bad
except FileNotFoundError:
    raise Exception("failed")
# good
except FileNotFoundError as error:
    raise CatalogMissing(f"No catalog file at {path}") from error
```
**Applies to.** code (in a design, only an error named so broadly that callers cannot act on it)
**Severity.** medium
**Source.** [Sonar S112](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S112.html). PMD, [PMD best-practice rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml), PreserveStackTrace. [Ruff raise-without-from B904](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_bugbear/rules/raise_without_from_inside_except.rs). [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 2.4.4 and 3.10.2. [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), exception chaining. D. Bergh Johnsson, [Distinguish Business Exceptions from Technical](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_21/README.md).

### C9 Failure hidden in a normal value
**Rule.** Do not signal an error or a missing result with a value that looks like a real one. For "no items", return an empty collection, not null.
**Violation.** Returning `-1`, `0`, `""` or a special string to mean "failed" or "not found". Returning null or `None` where the signature or comment does not say it may. A function whose return type is a list, set or map that can return null.
**Not a violation.** An optional type (`Optional<T>`, `T | None`, `Option`), a second "ok" or error result, or a result type: these show absence in the signature. A language idiom that everybody checks, such as `indexOf` returning -1 in a standard library. A collection where "unknown" and "empty" truly differ, if this is documented.
**Fix.** Return an empty collection, declare the optional type, or raise an error. Use whichever the language prefers: errors as values in Go and Rust, exceptions in Python, Java and C#.
**Example.**
```python
# bad
def price_of(sku) -> int:
    return prices.get(sku, -1)
# good
def price_of(sku) -> int | None:
    """Return the price, or None if the item is not sold."""
    return prices.get(sku)
```
**Applies to.** both
**Severity.** high, low when `None` is returned correctly and only the declaration is missing
**Source.** [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "In-band errors". [Sonar S1168](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1168.html). PMD, [PMD error-prone rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/errorprone.xml), ReturnEmptyCollectionRatherThanNull (it cites Effective Java, item 54).

## Names

### C10 Misleading name (linguistic antipattern)
**Rule.** A name must match what the thing is and does. If the name and the behaviour disagree, one of them changes.
**Violation.** The name promises something the type or body contradicts: `is_...` that does not give a yes/no answer; `get_...` that creates or deletes; `set_...` that also returns a computed result; `validate_...` that neither returns nor raises anything; a plural holding one item, or a singular holding many; `customer_list` that is a map; `add_month` that adds a day. Opposites in one signature, such as `disable()` returning `is_enabled`.
**Not a violation.** A name that is only imprecise: that is C11. A hidden write: report under C1 only. A setter that returns the object for chaining, where that is the style. In Go, getters without `get`.
**Fix.** Rename (Change Function Declaration, Rename Variable), or change the behaviour to fit.
**Example.**
```python
# bad
def validate_order(order):
    if not order.lines:
        log("empty order")
# good
def require_lines(order):
    if not order.lines:
        raise EmptyOrder(order.id)
```
**Applies to.** both
**Severity.** high
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), on names a reader trusts without opening the body. McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Function names should say what they do". The catalogue is Arnaoudova, Di Penta and Antoniol, "Linguistic antipatterns" (seen in search extracts only).

### C11 Vague name
**Rule.** A name must tell a new reader what the thing is or does without reading the code behind it. The wider its scope, the more it must say.
**Violation.** A field, function, class or parameter visible beyond a few lines whose whole name is a word that fits anything: `data`, `info`, `item`, `value`, `tmp`, `result2`, `obj`, `thing`, `flag`; `handle`, `process`, `manage`, `do_it`; or `foo` and `bar`. Two names told apart only by a number or filler word (`order1` and `order2`, `product_info` and `product_data`). Test: if the name would suit three unrelated things in the same file, it is vague.
**Not a violation.** A local with a scope of a few lines (`result` just before `return result`). `item`, `value` or `key` in code that is generic by design. Terms fixed by a framework (`handle` on a request handler), or numbers with a real meaning (`address_line_1`, `x1` and `x2`).
**Fix.** Rename to the role it plays. If no precise name can be found, look at whether the thing has one clear job (C15).
**Example.**
```python
# bad
def process(data): ...
# good
def cancel_overdue_bookings(bookings): ...
```
**Applies to.** both
**Severity.** medium
**Source.** [Google, What to look for in a code review](https://raw.githubusercontent.com/google/eng-practices/master/review/reviewer/looking-for.md), "Naming". [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Choosing Names". [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.16. Pylint, [Pylint options and defaults](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/configuration/all-options.rst), `bad-names`.

### C12 Quantity without a unit or meaning
**Rule.** A number that measures something must show its unit, in its type or its name. A limit must show whether it is a minimum or a maximum.
**Violation.** A bare numeric parameter, field or setting named `timeout`, `delay`, `duration`, `size`, `weight`, `distance` or `price`, with no unit in the name, the type or the documentation. `limit` or `range` where the reader cannot tell which end, or whether the end is included.
**Not a violation.** A type that carries the unit (`Duration`, `timedelta`, `Money`). Counts (`copies`, `page_count`). A unit stated once for the whole module, or fixed by a well-known standard.
**Fix.** Use a unit type, which is stronger, or add the unit to the name: `timeout_seconds`, `max_weight_kg`, `first_page` and `last_page`.
**Example.**
```python
# bad
def hold_seat(seat, time): ...
# good
def hold_seat(seat, hold_minutes): ...
```
**Applies to.** both
**Severity.** medium
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), P.1 and I.4 (a speed with no unit, and a blink time that may be seconds or milliseconds). The advice on names is from The Art of Readable Code, chapters 2 and 3 (not opened).

### C13 Cryptic abbreviation
**Rule.** Use whole words. Keep single letters and short forms for tiny scopes and for abbreviations that people outside the project know.
**Violation.** Words with letters removed (`cstmr`, `bkng`, `qty_rsvd`), initials known only to the team, and single-letter names for parameters, fields or variables living beyond a short block. The names `l`, `O` and `I` anywhere.
**Not a violation.** `i`, `j`, `k` as indexes, `x`, `y` as coordinates, `e` for a caught error, `f` for an open file, `T` for a type parameter. Common abbreviations (`id`, `url`, `html`, `max`). Symbols from a cited formula. Go's convention of one- or two-letter receivers and short locals.
**Fix.** Rename Variable, spelling out the word.
**Example.**
```python
# bad
def calc(o, d): return o.t - d
# good
def discounted_total(order, discount): return order.total - discount
```
**Applies to.** both
**Severity.** low, medium in a public signature
**Source.** [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.16 and 3.16.1. [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Choosing Names". [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "Single-letter variable names". [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Names to Avoid". Hofmeister, Siegmund and Holt (search extract) report faster comprehension with whole words. Other studies found no clear effect.

### C14 One word per concept, one naming convention
**Rule.** Use one term for one concept and one letter-case style throughout. Do not repeat in a name what its class or type already says.
**Violation.** Two terms for the same thing in one file or design (`customer`, `client` and `user` for one person; `fetch`, `load` and `retrieve` for one action). One term for two different things. Mixed `camelCase` and `snake_case` for the same kind of name. Type prefixes or suffixes (`strName`, `iCount`, `id_to_name_dict`). A class name repeated in its fields (`Order.order_total`).
**Not a violation.** Different words for truly different things (`fetch` for a remote call, `get` for a local read). Two forms of one value in one scope (`limit_raw` and `limit`). Names set by an outside interface. Whatever the language's own guide requires: PEP 8, gofmt and Go style, Java camel case. An older file that keeps one style of its own throughout: judge a file against itself first. A type that imitates a standard library type and copies its style.
**Fix.** Pick the term the domain uses and rename the others.
**Example.**
```python
# bad
get_member(id); load_reader_loans(id); remove_patron(id)
# good
get_member(id); get_member_loans(id); remove_member(id)
```
**Applies to.** both
**Severity.** medium for two terms or one term with two meanings, low for the rest
**Source.** McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Use the same vocabulary" and "Don't add unneeded context". [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), NL.5. [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "Variable name vs. type". [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Naming". [Software Engineering at Google, ch. 8](https://abseil.io/resources/swe-book/html/ch08.html).

## Functions and signatures

### C15 One logical operation
**Rule.** A function does one thing that can be stated in one plain sentence.
**Violation.** At least one of these. (a) An honest one-sentence description needs "and" between unrelated jobs, for example reading input, computing a price and sending mail. (b) The body splits into blocks, each under its own heading comment, that share few variables. Name the separate jobs in the report.
**Not a violation.** A coordinating function that only calls named steps in order. Steps that belong together, such as lock, act, unlock. Several lines serving one result. Length by itself: that is C16. Steps at mixed levels of detail that serve one job: that is O5.
**Fix.** Extract Function for each separate job. Split Phase when one part prepares data for the next.
**Example.**
```python
# bad
def checkout(basket):
    total = 0
    for line in basket.lines:
        total += line.price * line.count
    smtp = connect(MAIL_HOST)
    smtp.send(basket.owner.email, f"Total {total}")
# good
def checkout(basket):
    total = basket_total(basket)
    send_receipt(basket.owner, total)
```
**Applies to.** both
**Severity.** medium
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), F.1 and F.2. Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Method Length", with Ousterhout's objections to the rule.

### C16 Long function
**Rule.** Keep a function short enough to read as a whole. Past the limit, look for separable parts and take them out.
**Violation.** More than 60 lines of code, not counting blank lines and comments: this is Detekt's default and the "one screen" of the C++ Core Guidelines. From 40 to 60 lines (40 is where Google suggests a second look), report only if you can name a part that could be lifted out with few parameters. State the count.
**Not a violation.** A long but flat function: one table, one simple `switch`, one declaration of a page or a query. Test data. Any function under 40 lines, whatever its number of statements.
**Fix.** Extract Function, but only for parts that can be understood alone (C17).
**Example.**
```python
# bad
def import_catalog(path):   # 95 lines: parse, check, save, report
    ...
# good
def import_catalog(path):
    records = parse_catalog(path)
    accepted, rejected = check_records(records)
    save_records(accepted)
    return ImportReport(len(accepted), rejected)
```
**Applies to.** code
**Severity.** medium
**Source.** [Detekt default configuration](https://raw.githubusercontent.com/detekt/detekt/main/detekt-core/src/main/resources/default-detekt-config.yml), `LongMethod` 60. [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.18. [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), F.3. [ESLint max-lines-per-function](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/max-lines-per-function.md), default 50. Pylint, [Pylint options and defaults](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/configuration/all-options.rst), `max-statements` 50. Chowdhury, Uddin and Holmes (search extract) suggest under 24 lines for Java methods.

### C17 Over-decomposition (conjoined methods)
**Rule.** Do not split a function into pieces that cannot be understood apart. A piece earns its place when its name and signature let the reader skip its body.
**Violation.** A private function called from one place that meets one of these. (a) Its name says nothing that its body does not already say as plainly, such as a function that passes its arguments on under the same name. (b) It works only under a condition set up by its caller, and nothing says so. (c) Its effect must be known to follow the caller, but the name hides it. Also: a chain of three or more one-use helpers the reader must open together to follow one calculation.
**Not a violation.** A short function with a meaningful name used in several places. A one-use helper that hides real detail behind a simple signature. A named predicate for a complex condition (C24). Short methods an interface or framework requires. A function of one line whose name gives the purpose where the body gives only the means, such as `highlight()` calling `reverse()`.
**Fix.** Inline Function, then extract along a better line if one exists.
**Example.**
```python
# bad
def clear_total(self): self.total = 0
def clear_points(self): self.points = 0
def start(self):
    self.clear_total()
    self.clear_points()
# good
def start(self):
    self.total = 0
    self.points = 0
```
**Applies to.** both
**Severity.** medium
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Method Length": both agree that code can be split too far. bugzmanov, [critique of Clean Code, "Small!"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_31.md). M. Fowler, [Function Length](https://martinfowler.com/bliki/FunctionLength.html); J. Ousterhout, [A Philosophy of Software Design, extract](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf), 9.8.

### C18 Long parameter list
**Rule.** Keep parameters few. When a call needs many values, group those that belong together, or ask whether the function does too much.
**Violation.** More than 5 parameters, which is the default limit in Pylint and Detekt. Count them all except `self` or `this`. For a constructor, more than 6 (Detekt). State the count.
**Not a violation.** The constructor of a plain data record. Optional settings passed by name with defaults, where usual calls use few of them. A signature fixed by an interface or framework. Dependencies injected into a constructor: too many of those is a question of class responsibility.
**Fix.** Introduce Parameter Object, Preserve Whole Object, or split the function.
**Example.**
```python
# bad
def book(name, email, phone, room, start, end, guests): ...
# good
def book(guest: Contact, room: Room, stay: DateRange, guests: int): ...
```
**Applies to.** both
**Severity.** medium
**Source.** [Pylint options and defaults](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/configuration/all-options.rst), `max-args` 5. [Detekt default configuration](https://raw.githubusercontent.com/detekt/detekt/main/detekt-core/src/main/resources/default-detekt-config.yml), `LongParameterList` 5 and 6. [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), I.23. [Sonar S107](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S107.html), default 7. [ESLint max-params](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/max-params.md), default 3. PMD, [PMD design rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/design.xml), ExcessiveParameterList, 10.

### C19 Flag argument
**Rule.** Do not pass a boolean that makes the function choose between two behaviours. Offer two functions, or a named choice.
**Violation.** A boolean parameter tested in the body to run one of two different paths. Or a call with a bare `true`, `false`, `None` or `null` whose meaning cannot be read there: `ship(order, True, False)`. A function that guesses which behaviour is wanted from the content of a value: a text that is a path if it ends in `.txt` and the content itself otherwise.
**Not a violation.** A boolean that is simply data to store or show (`Member(active=True)`), or that the caller passes on from data it holds (`set_visible(checkbox.checked)`). A flag that must be passed by name (`sort(items, reverse=True)`, a keyword-only argument), if both paths share most of the code. A private function with a flag, called only by the separately named public functions that hide it. A function that works out the choice from its argument's own state (an elite customer gets premium booking).
**Fix.** Remove Flag Argument: one function for each behaviour. Otherwise use an enum, or force the argument to be named.
**Example.**
```python
# bad
send(order, True)
# good
send_express(order)
send(order, speed=Speed.EXPRESS)   # also good
```
**Applies to.** both
**Severity.** medium
**Source.** [Sonar S2301](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2301.html). Ruff, [boolean-type-hint-positional-argument FBT001](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_boolean_trap/rules/boolean_type_hint_positional_argument.rs). [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Function Argument Comments". McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md). M. Fowler, [Flag Argument](https://martinfowler.com/bliki/FlagArgument.html). G. Hohpe, [Convenience Is not an -ility](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_19/README.md). A critic's limit on the rule: [critique of Clean Code, "Function Arguments"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_35.md).

### C20 Parameters that are easily swapped
**Rule.** Two neighbouring parameters of the same type, whose order matters, must be told apart by the type system or by name at the call.
**Violation.** Adjacent parameters of one basic type where swapping them still compiles or runs and gives a wrong result: `transfer(from_id: str, to_id: str)`, `resize(int, int)`, called by position.
**Not a violation.** Order that does not matter (`max(a, b)`). A pair with a universal order (`x, y`, `min, max`, `start, end`). Different types. Arguments that must be passed by name.
**Fix.** Use a small type for each role, one object for the pair, or keyword-only arguments.
**Example.**
```python
# bad
def move_copies(source: str, target: str, count: int): ...
# good
def move_copies(*, source: str, target: str, count: int): ...
```
**Applies to.** both
**Severity.** low, medium when the mix-up would lose or corrupt data
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), I.24 and I.4.

### C21 Inconsistent return
**Rule.** Every path through a function returns the same kind of thing. If one path returns a value, all paths do so explicitly.
**Violation.** Some branches return a value and others fall off the end or use a bare `return`. One branch returns a list and another a string, a number or `False`.
**Not a violation.** A declared union or optional type with each path written out. A path that ends by raising. Several early returns of the same kind. A declared return type the compiler enforces.
**Fix.** Write the missing return. If the results really differ in kind, split the function or raise for the failing case.
**Example.**
```python
# bad
def find_loan(id):
    if id in loans:
        return loans[id]
# good
def find_loan(id) -> Loan | None:
    if id in loans:
        return loans[id]
    return None
```
**Applies to.** both
**Severity.** medium
**Source.** [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Programming Recommendations". [ESLint consistent-return](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/consistent-return.md). Pylint, [Pylint checker features](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), R1710.

## Conditions and expressions

### C22 High cognitive complexity
**Rule.** Keep the flow of a function easy to follow. Break it up or flatten it when branches and loops pile up.
**Violation.** A Cognitive Complexity above 15, the SonarSource default. Count +1 for each `if`, loop, `switch`, `catch` and ternary, and +1 more for each level it is nested in. Count a flat +1 for each `else` or `else if`, for each run of the same logical operator (`a and b and c` is one run), for a jump to a label, and for recursion. Give the count and the worst block.
**Not a violation.** Many method calls: they count zero. A flat `switch`: it counts one. Generated equality and hash methods. A count of 13 to 17 made by hand is uncertain: report it as "near the limit".
**Fix.** Extract Function for the deepest block, Replace Nested Conditional with Guard Clauses, Decompose Conditional.
**Example.**
```python
# bad: 1 + 2 + 3 + 4 + 1 + 5 = 16
for order in orders:                  # +1
    if order.open:                    # +2 (nested once)
        for line in order.lines:      # +3
            if line.missing:          # +4
                reorder(line)
            else:                     # +1
                check(line)
                if line.late: ...     # +5
# good
for order in open_orders(orders):
    reorder_missing_lines(order)
```
**Applies to.** code
**Severity.** high above 25, medium from 16 to 25 (the 25 is this file's own cut, not a tool's)
**Source.** [Sonar S3776](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3776.html) and its check, [Sonar S3776 check](https://raw.githubusercontent.com/SonarSource/sonar-java/master/java-checks/src/main/java/org/sonar/java/checks/CognitiveComplexityMethodCheck.java), default 15. PMD, [PMD metrics, Cognitive Complexity](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/metrics/JavaMetrics.java), for the counting rules. Muñoz Barón, Wyrich and Wagner (search extract) found that the score follows reading time and perceived difficulty, with mixed results for correct understanding.

### C23 Deep nesting (missing guard clauses)
**Rule.** Deal with special cases first and leave. Keep the normal path at the lowest level of indentation.
**Violation.** Control blocks nested more than 4 deep, the default limit in ESLint and Detekt. Or, at any depth: the whole body wrapped in one `if` with nothing or only an error after it, or an `else` after a branch that already returned, threw or continued.
**Not a violation.** An `if`/`else` between two equal cases. An `else` in languages where `if` is an expression giving the value (Kotlin, Rust, Scala). Depth that comes from class, function or `with` lines: count control flow only.
**Fix.** Replace Nested Conditional with Guard Clauses. Extract the inner loop or block.
**Example.**
```python
# bad
def renew(loan):
    if loan.active:
        if not loan.reserved:
            loan.extend()
# good
def renew(loan):
    if not loan.active or loan.reserved:
        return
    loan.extend()
```
**Applies to.** code
**Severity.** medium for depth, low for a stray `else`
**Source.** [ESLint max-depth](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/max-depth.md). [Detekt default configuration](https://raw.githubusercontent.com/detekt/detekt/main/detekt-core/src/main/resources/default-detekt-config.yml), `NestedBlockDepth` 4. [Sonar S134](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S134.html), 3. Pylint, [Pylint options and defaults](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/configuration/all-options.rst), `max-nested-blocks` 5. [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "Indent error flow". Beck, Tidy First?, "Guard Clauses" (search extract), who also warns against seven or eight guards in one routine.

### C24 Complex or negated condition
**Rule.** Give a complicated condition a name. State conditions in the positive where there is a choice.
**Violation.** More than 3 conditions joined by `and`, `or` or their symbols in one test (Detekt; Sonar allows three operators). Double negatives: `not is_not_found`, `!disabled` where an `enabled` would do. An inverted comparison such as `!(a == b)`. A negated test with an `else`.
**Not a violation.** Field-by-field equality methods. A single negation in a guard clause. A chain of three or fewer plain checks.
**Fix.** Decompose Conditional or Extract Variable, using a name for what it means in the domain. Swap the branches to remove a negation.
**Example.**
```python
# bad
if user.age >= ADULT_AGE and user.paid and not user.blocked and room.free: ...
# good
may_book = user.is_adult and user.in_good_standing
if may_book and room.free: ...
```
**Applies to.** code (a negated name such as `is_not_active` applies to a design too)
**Severity.** medium for long conditions, low for negation
**Source.** [Detekt default configuration](https://raw.githubusercontent.com/detekt/detekt/main/detekt-core/src/main/resources/default-detekt-config.yml) and [Detekt ComplexCondition](https://raw.githubusercontent.com/detekt/detekt/main/detekt-rules-complexity/src/main/kotlin/dev/detekt/rules/complexity/ComplexCondition.kt), `ComplexCondition` 3. [Sonar S1067](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1067.html). [Sonar S1940](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1940.html). [ESLint no-negated-condition](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-negated-condition.md). Pylint, [Pylint options and defaults](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/configuration/all-options.rst), `max-bool-expr` 5. McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Encapsulate conditionals" and "Avoid negative conditionals".

### C25 Tricky expression
**Rule.** One expression does one thing. Do not hide an assignment, a second effect or a second decision inside it.
**Violation.** A ternary inside another ternary. An assignment or `++` inside a larger expression or condition. One line that chains several transformations and tests, so that a reader must work from the inside out. Two statements packed on one line.
**Not a violation.** One short ternary. The language's own form for "assign and test" when it stands alone (`:=` in Python, `if let` in Rust, `if x, err := f()` in Go). Fluent chains written one step per line. An ordinary comprehension with one loop and one filter.
**Fix.** Extract Variable (an explaining variable) with a meaningful name, or a plain `if`.
**Example.**
```python
# bad
label = "late" if days > 0 else "due" if days == 0 else "ok"
# good
if days > 0:
    label = "late"
elif days == 0:
    label = "due"
else:
    label = "ok"
```
**Applies to.** code
**Severity.** medium
**Source.** [Sonar S3358](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3358.html). [ESLint no-nested-ternary](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-nested-ternary.md). [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), ES.40. PMD, [PMD error-prone rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/errorprone.xml), AssignmentInOperand. [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 2.11.4. Cates, Yunik and Feitelson (search extract): well-named intermediate variables help, badly named ones can harm.

### C42 Member reached by a computed name
**Rule.** Name fields and methods in the code. Do not reach them through strings that a reader cannot trace.
**Violation.** Ordinary code reads, sets or calls a member through a string built or stored elsewhere (`getattr(obj, field)`, `obj[method]()`, reflection), so a search for the member's name does not find this use. It is worse when the string comes from a request, a file or a database: then say so.
**Not a violation.** Serialisers, object mappers, test tools, plug-in loaders and framework code, whose job is to handle any type. A map whose keys are data. A lookup table from allowed names to functions written out in the code. Reflection that opens a private member: that is O15.
**Fix.** Call the member directly, or use a written-out table from name to function.
**Example.**
```python
# bad
getattr(report, "export_" + request.args["format"])()
# good
EXPORTERS = {"pdf": report.export_pdf, "csv": report.export_csv}
EXPORTERS[fmt]()
```
**Applies to.** code
**Severity.** medium, high if the name comes from outside
**Source.** [Software Engineering at Google, ch. 8, Style Guides and Rules](https://abseil.io/resources/swe-book/html/ch08.html), "Avoid error-prone and surprising constructs".

### C26 Magic literal
**Rule.** Give a name to a number or string whose meaning is not plain where it stands.
**Violation.** A literal used in a comparison, a calculation or a call, where the reader must guess what it stands for (`if age >= 67`, `status == "X3"`). The same unexplained value written in two or more places of one module.
**Not a violation.** A fixed set of states or kinds kept as strings or numbers: that is S15. A rule, limit or list stated in two modules: that is S6. `0`, `1`, `-1`, `""`, `true` and `false` in their usual roles. A literal explained by its argument name (`retries=3`) or by being assigned to a constant. Exact arithmetic everybody knows (`/ 2` for a half, `* 100` for a percentage). Literals in tests that are the example itself. A constant that only repeats the value (`SEVEN = 7`) does not fix anything.
**Fix.** Replace Magic Literal with a constant named for its meaning.
**Example.**
```python
# bad
if loan.days > 21: ...
# good
LOAN_PERIOD_DAYS = 21
if loan.days > LOAN_PERIOD_DAYS: ...
```
**Applies to.** both (in a design: a rule stated with a bare number that has no name or reason)
**Severity.** medium, high when copies can drift apart
**Source.** [Sonar S109](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S109.html). [Ruff magic-value-comparison PLR2004](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/pylint/rules/magic_value_comparison.rs). [ESLint no-magic-numbers](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-magic-numbers.md). [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), ES.45. PMD, [PMD error-prone rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/errorprone.xml), AvoidLiteralsInIfCondition.

## Calls to other systems

### C38 Remote call in a loop
**Rule.** Do not ask a database or another service once for each item of a list when one request could fetch them all.
**Violation.** A query, HTTP call or lazily loaded relation inside a loop over a list whose length is not limited. Quote the loop and the call. In a design: a step such as "for each order, ask the customer service for the name".
**Not a violation.** A short list with a stated limit. A remote side that offers no request for many. Calls that must happen one by one, such as a payment for each order. A relation that the query loads in advance.
**Fix.** Fetch by a list of identifiers, join or load in advance, or run the calls side by side.
**Example.**
```python
# bad
for loan in loans: names.append(members.get(loan.member_id).name)
# good
by_id = members.get_many({loan.member_id for loan in loans})
names = [by_id[loan.member_id].name for loan in loans]
```
**Applies to.** both
**Severity.** medium
**Source.** R. Stafford, [Inter-Process Communication Affects Application Response Time](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_41/README.md); Percival and Gregory, Architecture Patterns with Python, [ch. 12](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_12_cqrs.asciidoc), "SELECT N+1".

## Comments and leftovers

### C27 Comment contradicts the code
**Rule.** A comment, docstring or example must agree with the code beside it. Change both together.
**Violation.** The comment names a parameter that does not exist, a wrong default, unit, return value or error, or describes a step the code does not do. Quote both sides. In a design: prose that disagrees with the signature or diagram it describes.
**Not a violation.** A comment that says less than the code, or states intent at a higher level. A note about planned work marked as such.
**Fix.** Find out which side is right and correct the other. Do not assume the comment is the wrong one.
**Example.**
```python
# bad
RETRY_LIMIT = 3   # try five times
# good
RETRY_LIMIT = 3   # the payment provider blocks a fourth attempt
```
**Applies to.** both
**Severity.** high
**Source.** [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Comments". [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), NL.2: when code and comment disagree, both may be wrong. Wen, Nagy, Bavota and Lanza (search extract) studied how such mismatches arise over 1,500 Java projects.

### C28 Missing contract or reason
**Rule.** Write down what a caller must know and cannot see in the signature. Next to surprising code, write down why it is so.
**Violation.** For an interface: a public function whose side effects, meaning of null, units, order of results or errors raised are not obvious and not stated. For a setting that a user or operator must fill in: nothing says how to choose its value, and there is no default. For an implementation: a workaround, a deliberate oddity, a regular expression beyond the simple, a chosen limit or an unusual algorithm with no word of explanation. Name the question the reader is left with: no question, no violation.
**Not a violation.** A small function whose name, types and parameters answer everything. An unstated or unchecked precondition: that is O20. Accessors, overrides whose base is documented, tests with a descriptive name. A missing docstring by itself.
**Fix.** Add an interface comment that covers use and not the inner workings, or a short comment giving the reason. If renaming or a type removes the question, prefer that.
**Example.**
```python
# bad
def add_song(title, authors): ...
# good
def add_song(title, authors):
    """Add a song. Authors are in credit order.
    Raises DuplicateSong if title and authors both match an existing song."""
```
**Applies to.** both
**Severity.** medium, high for an unstated side effect
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Comments". [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.8.3 and 3.8.5. [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Function Comments" and "Implementation Comments". [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), NL.2. J. Ousterhout, [CS 190, Writing Comments](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=comments). [Software Engineering at Google, ch. 10](https://abseil.io/resources/swe-book/html/ch10.html).

### C29 Comment repeats the code
**Rule.** Do not write a comment that says only what the next line or the name already says.
**Violation.** The comment uses the same words as the code: `# increment count` over `count += 1`, or `"""Gets the name."""` on `get_name`. Closing-brace labels, change logs and author names kept in comments.
**Not a violation.** A comment that adds a reason, a limit, a unit or an example. A one-line summary over a block that is hard to read. Docstrings a published interface or the project's tools require. Given/when/then marks in a test. Headings that divide a long file into named sections.
**Fix.** Delete it, or replace it with the reason.
**Example.**
```python
# bad
count = count + 1   # add one to count
# good
count = count + 1   # the cover page is not in the file
```
**Applies to.** both
**Severity.** low
**Source.** [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Inline Comments". [Google, What to look for in a code review](https://raw.githubusercontent.com/google/eng-practices/master/review/reviewer/looking-for.md), "Comments". [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Explanatory Comments". [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), NL.1. McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), on journal comments and positional markers.

### C39 Inner workings in an interface comment
**Rule.** The comment on a public function, class or module tells a user how to use it. How it works inside, and why it was built so, goes next to the inner code or in a design record.
**Violation.** The comment on a public item names private helpers, internal fields or the steps of the algorithm, or tells the history of a design decision, and a caller would neither see nor need it. Quote the sentence.
**Not a violation.** Facts a caller can feel: cost, blocking, thread safety, order of results, storage used, limits. The general idea, when it is needed to use the thing correctly. Comments inside the body. A private function. An overview meant for maintainers and marked as such.
**Fix.** Move the sentence into the body or the design record. State the effect on the caller instead, if there is one.
**Example.**
```python
# bad
def find(key):
    """Walks _buckets with linear probing; we dropped chaining in v2."""
# good
def find(key):
    """Returns the entry for key, or None if it is absent."""
```
**Applies to.** both
**Severity.** low
**Source.** [Software Engineering at Google, ch. 10, Documentation](https://abseil.io/resources/swe-book/html/ch10.html), "Reference Documentation" and "The Parameters of Good Documentation". J. Ousterhout, [CS 190, Writing Comments](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=comments).

### C30 Leftover code
**Rule.** Remove code that does nothing. Version control keeps the old text.
**Violation.** Statements that were commented out. Code after a `return` or `raise`. Private functions, parameters, variables or imports that nothing uses. A value assigned and then overwritten before it is read. Debug prints. A `TODO` or `FIXME` with no issue, date or condition for its removal.
**Not a violation.** Example code in documentation. A parameter unused but required by an interface, or marked by the convention `_name`. Code reached by reflection, a framework, a public interface or a plug-in: say "seems unused" when you cannot see all callers. A `TODO` that links to an issue.
**Fix.** Remove Dead Code. Turn a loose `TODO` into a tracked issue and link it.
**Example.**
```python
# bad
total = price * count
# total = total * 0.9
# good
total = price * count
```
**Applies to.** code (in a design: a parameter or field that no described step uses)
**Severity.** low, medium for an ignored parameter or overwritten value, which often marks a bug
**Source.** [Sonar S125](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S125.html). [Ruff commented-out-code ERA001](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/eradicate/rules/commented_out_code.rs). [Sonar S1144](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1144.html). [Sonar S1172](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1172.html). [Sonar S1854](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1854.html). [Ruff unused-variable F841](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/pyflakes/rules/unused_variable.rs). [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.12.

### C41 Deprecated with no way forward
**Rule.** A deprecation mark tells the reader what to do instead. An old form is kept only for callers who cannot be changed.
**Violation.** One of these. (a) `@deprecated`, a warning or a comment such as "old, do not use" that names no replacement or next step. (b) An old function kept only to forward to the new one, when all its callers are in the same code base and can be changed now. Quote the mark, and for (b) list the callers.
**Not a violation.** A mark that says the feature is going away with no replacement. An old form kept for users outside the code base, or while a stated migration goes on (S8). For (b), callers you cannot see: ask, do not report.
**Fix.** Name the replacement in the mark. For (b), change the callers and delete the old function.
**Example.**
```python
# bad
@deprecated("do not use")
def ship(order): ...
# good
@deprecated("use dispatch(order, carrier); removed in 3.0")
def ship(order): ...
```
**Applies to.** both
**Severity.** low
**Source.** [Software Engineering at Google, ch. 15](https://abseil.io/resources/swe-book/html/ch15.html), "Deprecation Warnings", for (a). M. Fowler, [Public versus Published Interfaces](https://martinfowler.com/ieeeSoftware/published.pdf), for (b).

## Variables and numbers

### C31 One purpose, smallest scope
**Rule.** A variable holds one thing from start to finish, is declared where it is first needed with its value, and is visible only where it is used.
**Violation.** One variable given a second, unrelated meaning later on (`x` is a price, then a count). A parameter overwritten with a different value. A loop counter changed inside the loop body. A variable declared at the top of a function and first used many lines below, or after an early return that makes it pointless. A loop variable or temporary read outside the block it belongs to.
**Not a violation.** Accumulators and counters. Normalising a parameter in the first lines (`name = name.strip()`, or `None` to a default), where the meaning stays the same. Languages or old dialects that require declarations at the top. Rebinding under the same name where that is the idiom (Rust).
**Fix.** Split Variable. Slide Statements to bring a declaration next to its use. Prefer constants (`const`, `final`, `val`) where the language has them.
**Example.**
```python
# bad
temp = order.total * TAX_RATE
save_tax(temp)
temp = order.customer.email
notify(temp)
# good
tax = order.total * TAX_RATE
save_tax(tax)
notify(order.customer.email)
```
**Applies to.** code
**Severity.** medium for a second meaning, low for distance
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), ES.5, ES.21, ES.26 and ES.86. [Sonar S1941](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1941.html). [Sonar S1226](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1226.html). PMD, [PMD best-practice rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml), AvoidReassigningParameters. [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Local Variables".

### C37 Money in floating point
**Rule.** Keep money, and other amounts that must add up exactly, in a decimal type or in whole small units, not in a binary float.
**Violation.** A price, balance, tax or total typed as `float` or `double`, or built from a literal such as `19.99` and then added, multiplied or compared for equality.
**Not a violation.** A float used only to draw a chart or show an estimate. Physical measurements and statistics. A language whose only number type is a float, if amounts are kept as whole cents.
**Fix.** `Decimal` made from text, `BigDecimal`, or whole cents; best inside a `Money` type (A7).
**Example.**
```python
# bad
total: float = 0.1 + 0.2            # 0.30000000000000004
# good
total = Decimal("0.10") + Decimal("0.20")
```
**Applies to.** both
**Severity.** high
**Source.** C. Allison, [Floating-point Numbers Aren't Real](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_33/README.md).

## Tests

### C32 Test that cannot fail
**Rule.** Every test checks an outcome, and would fail if the behaviour it names were broken.
**Violation.** A test with no assertion or expected error. An assertion that is always true (`assert result == result`, `assert True`). An assertion inside a `catch` or an `if` that may never run. An expected value worked out by the same formula as the code under test, or by calling it. An assertion that a plainly wrong result would also pass, when the exact result is known: only the length, only "not empty" or only "not null".
**Not a violation.** A test named as a smoke test ("starts without error"). Assertions made by a shared helper, a mock check or a snapshot tool. An "expects an error" block. A result that is not fixed, such as a generated id or a time, where only its form can be checked.
**Fix.** Assert the visible result with a literal expected value.
**Example.**
```python
# bad
def test_discount():
    assert discount(order) == order.total * RATE
# good
def test_member_gets_ten_percent_off():
    assert discount(member_order(total=200)) == 20
```
**Applies to.** code
**Severity.** high
**Source.** [Sonar S2699](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2699.html). [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), Unknown Test and Redundant Assertion. PMD, [PMD best-practice rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml), UnitTestShouldIncludeAssert. [Google, What to look for in a code review](https://raw.githubusercontent.com/google/eng-practices/master/review/reviewer/looking-for.md), "Tests". [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Don't Put Logic in Tests". K. Henney, [Test Precisely and Concretely](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_81/README.md).

### C33 Logic in a test
**Rule.** Write tests as straight lines. Keep branches, loops and calculations out of them.
**Violation.** `if`, `switch`, a hand-written loop or `try`/`catch` in a test body, or in a helper that decides from its input what to expect. An expected value built by joining strings or by arithmetic. A fixed `sleep` used to wait.
**Not a violation.** The framework's parameterised or table-driven tests, including the Go loop over a table of cases. A loop that builds plain input data. Property-based tests. The framework's own form for expected errors. A helper that checks one simple fact and needs a loop to do so, such as `assert_user_has_access(user, account)`.
**Fix.** Write the values out. Turn a loop of cases into a parameterised test, and a branch into two tests. Wait for a condition, not for a time.
**Example.**
```python
# bad
for user in users:
    if user.banned: assert not forum.has(user)
    else: assert forum.has(user)
# good
def test_banned_user_is_not_registered():
    forum.register(banned_user)
    assert not forum.has(banned_user)
```
**Applies to.** code
**Severity.** medium
**Source.** [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Don't Put Logic in Tests". [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), Conditional Test Logic and Sleepy Test. [Sonar S2925](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2925.html). [Software Engineering at Google, ch. 12](https://abseil.io/resources/swe-book/html/ch12.html), "Shared Helpers and Validation".

### C34 One behaviour per test, named after it
**Rule.** A test covers one behaviour, and its name states the situation and the expected result.
**Violation.** Several rounds of acting and asserting on unrelated behaviours in one test. A name with "and" joining two outcomes. A name that gives only the method (`test_update`) or a number (`test_2`). One test for a whole method with many cases inside. The same general helper (`validate_all(...)`) ends many tests and checks a range of conditions, so that no single test shows which one it is about.
**Not a violation.** Several assertions about one outcome. One scenario checked step by step on purpose, such as a timeout or an end-to-end flow. A short name inside a group whose title gives the rest. The number of assertions alone.
**Fix.** Split the test, one for each behaviour. Name it like `returns_seat_when_payment_fails`.
**Example.**
```python
# bad
def test_booking(): ...   # books, cancels, then checks the mail
# good
def test_cancelled_booking_frees_the_seat(): ...
def test_cancelled_booking_sends_a_refund_mail(): ...
```
**Applies to.** both (in a design: test cases listed by method name only)
**Severity.** medium
**Source.** [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Test Behaviors, Not Methods" and "Name tests after the behavior being tested". [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), Eager Test. [Sonar S5961](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S5961.html). McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Single concept per test". [Software Engineering at Google, ch. 12](https://abseil.io/resources/swe-book/html/ch12.html), "Shared Helpers and Validation".

### C35 Obscure test
**Rule.** The body of a test shows everything needed to see why the result is right, and nothing else.
**Violation.** The input that decides the result is hidden in a helper, a shared fixture or an outside file, so the expected value seems to come from nowhere. A long setup of values that do not matter to the case. Shared data named `ACCOUNT_1` or `user2`. A failure that could only read "expected true, was false".
**Not a violation.** Helpers that hide details with no bearing on the case, such as `new_member(age=17)` with defaults for the rest. Repeated lines between tests: some repetition is accepted if each test reads on its own.
**Fix.** Pass the deciding values through the helper as named arguments. Use an assertion that shows the actual and expected values.
**Example.**
```python
# bad
def test_total():
    assert total(make_order()) == 35
# good
def test_total_adds_shipping_to_the_price():
    order = make_order(price=30, shipping=5)
    assert total(order) == 35
```
**Applies to.** code
**Severity.** medium
**Source.** [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Make Your Tests Complete and Concise", "Tests and Code Sharing: DAMP, Not DRY" and "Write Clear Failure Messages". [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), General Fixture and Mystery Guest. [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "Useful test failures".

### C36 Test tied to the implementation
**Rule.** Test through the interface that real users call, and check what the code promises, not the inner steps that lead to it. A correct rewrite should leave the test green.
**Violation.** One of these. (a) A test reads a private field or calls a private function, or a member was made public only for the tests. (b) The only evidence is a check that inner calls were made, in which order or with which arguments (`verify(db).put(...)`, `assert_called_once_with` on a patched part of the same module), although the result could be read back through the public interface or a fake. (c) A mock check on a call that only reads (`verify(users).get_user(...)`). (d) A mock check demands exact arguments or calls that have nothing to do with the behaviour the test names. (e) A test fixes a detail the contract leaves open: `== -1` where any negative number is allowed, the full wording of a message, spacing, the order of an unordered result.
**Not a violation.** Checking a call that changes the outside world when that call is the promised result (a mail sent, a payment made) and no real or fake version can be used. A check on the number or order of calls when that is the behaviour, as with a cache. A fake with a real, simple implementation, such as an in-memory store. Stubs that only bring the code into the state the test needs. Direct tests of a support library with several users. A test of an output format that is itself the contract. A test reading an internal constant of its own module, which Google's Python guide allows.
**Fix.** Call the public operation and assert on the returned value or the final state. Replace the mock with the real object if it is fast and predictable, otherwise with a fake behind an interface of your own.
**Example.**
```python
# bad
accounts.create_user("ann")
db.put.assert_called_once_with("ann")
# good
accounts.create_user("ann")
assert accounts.get_user("ann") is not None
```
**Applies to.** code
**Severity.** medium
**Source.** Software Engineering at Google, [ch. 12](https://abseil.io/resources/swe-book/html/ch12.html), "Test via Public APIs" and "Test State, Not Interactions", and [ch. 13](https://abseil.io/resources/swe-book/html/ch13.html), "Interaction Testing". M. Fowler, [Mocks Aren't Stubs](https://martinfowler.com/articles/mocksArentStubs.html), "Coupling Tests to Implementations". K. Henney, [Test for Required Behavior, not Incidental Behavior](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_80/README.md). Percival and Gregory, Architecture Patterns with Python, [ch. 3](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_03_abstractions.asciidoc) and [ch. 6](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_06_uow.asciidoc) ("Don't Mock What You Don't Own"). [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.16.2.

### C40 Test that depends on its surroundings
**Rule.** A test sets up everything it needs, and gives the same result on any day, on any machine and in any order.
**Violation.** A unit test reads the real clock or an unseeded random source and its result depends on it; calls a server outside the test's control; uses a shared database or file that it did not create; or relies on something an earlier test left behind.
**Not a violation.** Integration and end-to-end tests that are marked or kept apart as such, though they too should create their own data. A temporary directory made and removed by the test. An in-memory file system, or a server the test itself starts and stops. A fixed wait: that is C33.
**Fix.** Pass in the clock, the random source and the client. Use a fake or a server the test controls. Create the data in the test.
**Example.**
```python
# bad
assert loan.is_overdue()                      # true only after 1 March
# good
assert loan.is_overdue(today=date(2024, 3, 2))
```
**Applies to.** code
**Severity.** medium
**Source.** Software Engineering at Google, [ch. 11](https://abseil.io/resources/swe-book/html/ch11.html), "Test Size" and "Properties common to all test sizes", and [ch. 13](https://abseil.io/resources/swe-book/html/ch13.html), "Determinism".

## Where the sources disagree

- **How short a function should be (C15, C16, C17).** Clean Code wants functions of a few lines and says that a block should be about one line. Ousterhout, bugzmanov and Google's guides do not accept a small fixed size. In their written debate Martin agrees that code can be split too far. Fowler becomes suspicious after about half a dozen lines, but holds that the distance between purpose and means matters, not the length. Ousterhout sees little gain once a function is down to a few dozen lines. In *97 Things Every Programmer Should Know* one essay likes five to ten lines and another sets 24. Tool limits run from 50 to 60 lines, while one study of Java suggests 24. Side taken: a limit at 60, a second look at 40, no reward for very short functions, and a rule against splitting too far.
- **Whether comments are a failure (C28, C29).** Clean Code treats a comment as a failure to express something in code. Ousterhout holds that an interface cannot be complete without comments. Google's guides ask for them on interfaces and on tricky parts. Side taken: a missing contract or reason is a violation, a missing comment as such is not, and an empty comment is a small one.
- **Long names in place of comments (C11, C17).** Martin prefers a long name for a private function. Ousterhout finds a name such as `isLeastRelevantMultipleOfLargerPrimeFactor` harder to read than a short name with a comment. Google ties detail to scope: wider scope, fuller name. Side taken: Google's. There is no violation for length alone.
- **Moving arguments into fields (C5).** Clean Code prefers functions with no arguments and moves a shared value into a field. Its critics answer that this only turns a visible input into hidden shared state. Side taken: the critics'.
- **How many parameters (C18).** ESLint 3, Pylint and Detekt 5, Sonar 7, PMD 10; Clean Code about 3 at most, Code Complete about 7. Side taken: 5, the middle value and the default of two tools.
- **Flag arguments (C19).** Clean Code and Sonar reject them. bugzmanov accepts one where splitting gains nothing, and suggests an enum. Ruff accepts a keyword-only boolean. Fowler avoids them; for a tangled body he keeps one hidden function with the flag behind two named ones, and he accepts a flag that carries a value from a screen or a data source. Side taken: report a boolean that picks a path, accept a named one that shares most of the code.
- **Query and command in one function (C1).** Meyer allows no exception. Fowler keeps `pop`, but would rather split an iterator's `next` into two methods. Many commands usefully return an id or a saved object. Side taken: only a write hidden behind a query name is a violation.
- **Exceptions or error values (C6, C9).** Clean Code prefers exceptions to error codes. Go and Rust return errors as values. For checks on outside input, Fowler returns a list of all the errors found and keeps exceptions for the unexpected. Side taken: follow the language. The violation is an error that can be missed.
- **Log and rethrow (C7).** Sonar and Google's Go guide advise against doing both. bugzmanov accepts it where local details would otherwise be lost. Side taken: a low violation, and only when the log adds nothing.
- **Several returns in one function (C21, C23).** Some tools cap them (Detekt 2, Pylint 6). Guard clauses need them, and both Sonar and Google's Go guide recommend that form. Side taken: early returns are fine, and no count is applied.
- **Nesting (C23).** Sonar allows 3 levels, ESLint and Detekt 4, Pylint 5. Side taken: 4.
- **Assertions per test (C34).** PMD's default is one, Sonar's is 25, and Google counts behaviours, not assertions. Side taken: Google's.
- **Mocks (C36).** Mockist testers, the London school, specify the calls between objects on purpose, as a design tool. Google found that such tests broke often and found few bugs. Percival and Gregory prefer fakes, but call that an instinct and not a settled matter. Fowler works in the classic style but presents both fairly. Side taken: check results first; check calls only where the call is the behaviour. A project that openly chose the mockist style can waive (b).
- **Short names (C13).** Studies differ on whether abbreviations slow readers down. Google warns against most of them, while Go's guide favours short names in small scopes. Side taken: whole words except in small scopes, with Go's convention respected.
- **Repetition in tests (C35).** In production code repetition is normally removed. In tests, Google accepts repetition where it makes each test readable alone. Side taken: Google's.

## Sources

### Opened and read, in full or in the parts used
- [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md)
- [critique of Clean Code, "Small!"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_31.md)
- [critique of Clean Code, "Function Arguments"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_35.md)
- [critique of Clean Code, "Have No Side Effects"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_36.md)
- [critique of Clean Code, "Error Handling"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_37.md)
- [critique of Clean Code, "Comments"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_4.md)
- [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md)
- [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst)
- [PEP 20](https://raw.githubusercontent.com/python/peps/main/peps/pep-0020.rst)
- [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md)
- [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md)
- [Google Java Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/javaguide.md)
- [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md)
- [Google Go Style Best Practices](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/best-practices.md)
- [Google, What to look for in a code review](https://raw.githubusercontent.com/google/eng-practices/master/review/reviewer/looking-for.md)
- [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html)
- Software Engineering at Google: [chapter 8](https://abseil.io/resources/swe-book/html/ch08.html), [chapter 10](https://abseil.io/resources/swe-book/html/ch10.html), [chapter 11](https://abseil.io/resources/swe-book/html/ch11.html), [chapter 12](https://abseil.io/resources/swe-book/html/ch12.html), [chapter 13](https://abseil.io/resources/swe-book/html/ch13.html), [chapter 15](https://abseil.io/resources/swe-book/html/ch15.html)
- John Ousterhout, A Philosophy of Software Design: chapters 6 and 21 and sections 9.8 and 12.6 read in the [author's extract](https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf); the rest known by summaries and lecture notes
- John Ousterhout, [CS 190 lecture notes, Writing Comments](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=comments)
- Martin Fowler: [Flag Argument](https://martinfowler.com/bliki/FlagArgument.html), [Command Query Separation](https://martinfowler.com/bliki/CommandQuerySeparation.html), [Function Length](https://martinfowler.com/bliki/FunctionLength.html), [Public versus Published Interfaces](https://martinfowler.com/ieeeSoftware/published.pdf), and parts of [Replacing Throwing Exceptions with Notification in Validations](https://martinfowler.com/articles/replaceThrowWithNotification.html) and [Mocks Aren't Stubs](https://martinfowler.com/articles/mocksArentStubs.html)
- Martin Fowler, [Changes for the 2nd Edition of Refactoring](https://martinfowler.com/articles/refactoring-2nd-changes.html): the refactoring names in the "Fix" lines follow that edition
- Percival and Gregory, Architecture Patterns with Python: [chapter 3](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_03_abstractions.asciidoc), [chapter 6](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_06_uow.asciidoc), [chapter 12](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_12_cqrs.asciidoc)
- 97 Things Every Programmer Should Know, edited by K. Henney: [Beauty Is in Simplicity](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_05/README.md), [Coding with Reason](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_15/README.md), [Convenience Is not an -ility](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_19/README.md), [Distinguish Business Exceptions from Technical](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_21/README.md), [Floating-point Numbers Aren't Real](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_33/README.md), [Inter-Process Communication Affects Application Response Time](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_41/README.md), [Test for Required Behavior, not Incidental Behavior](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_80/README.md), [Test Precisely and Concretely](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_81/README.md)
- [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md)
- [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html)
- [Pylint checker features](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst)
- [Pylint options and defaults](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/configuration/all-options.rst)
- [Detekt default configuration](https://raw.githubusercontent.com/detekt/detekt/main/detekt-core/src/main/resources/default-detekt-config.yml)
- [Detekt ComplexCondition](https://raw.githubusercontent.com/detekt/detekt/main/detekt-rules-complexity/src/main/kotlin/dev/detekt/rules/complexity/ComplexCondition.kt)
- [PMD design rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/design.xml)
- [PMD best-practice rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml)
- [PMD error-prone rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/errorprone.xml)
- [PMD metrics, Cognitive Complexity](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/metrics/JavaMetrics.java)
- [mutable-argument-default B006](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_bugbear/rules/mutable_argument_default.rs)
- [global-statement PLW0603](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/pylint/rules/global_statement.rs)
- [Ruff blind-except BLE001](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_blind_except/rules/blind_except.rs)
- [Ruff try-except-pass S110](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_bandit/rules/try_except_pass.rs)
- [Ruff raise-without-from B904](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_bugbear/rules/raise_without_from_inside_except.rs)
- [boolean-type-hint-positional-argument FBT001](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_boolean_trap/rules/boolean_type_hint_positional_argument.rs)
- [Ruff magic-value-comparison PLR2004](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/pylint/rules/magic_value_comparison.rs)
- [Ruff commented-out-code ERA001](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/eradicate/rules/commented_out_code.rs)
- [Ruff unused-variable F841](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/pyflakes/rules/unused_variable.rs)
- [ESLint max-depth](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/max-depth.md)
- [ESLint max-params](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/max-params.md)
- [ESLint max-lines-per-function](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/max-lines-per-function.md)
- [ESLint no-magic-numbers](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-magic-numbers.md)
- [ESLint no-param-reassign](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-param-reassign.md)
- [ESLint no-nested-ternary](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-nested-ternary.md)
- [ESLint no-negated-condition](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/no-negated-condition.md)
- [ESLint consistent-return](https://raw.githubusercontent.com/eslint/eslint/main/docs/src/rules/consistent-return.md)
- [Sonar S107](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S107.html)
- [Sonar S109](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S109.html)
- [Sonar S112](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S112.html)
- [Sonar S125](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S125.html)
- [Sonar S134](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S134.html)
- [Sonar S1067](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1067.html)
- [Sonar S1144](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1144.html)
- [Sonar S1168](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1168.html)
- [Sonar S1172](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1172.html)
- [Sonar S1226](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1226.html)
- [Sonar S1854](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1854.html)
- [Sonar S1940](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1940.html)
- [Sonar S1941](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S1941.html)
- [Sonar S2139](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2139.html)
- [Sonar S2301](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2301.html)
- [Sonar S2699](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2699.html)
- [Sonar S2925](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2925.html)
- [Sonar S3358](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3358.html)
- [Sonar S3776](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3776.html)
- [Sonar S5961](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S5961.html)
- [Sonar S3776 check](https://raw.githubusercontent.com/SonarSource/sonar-java/master/java-checks/src/main/java/org/sonar/java/checks/CognitiveComplexityMethodCheck.java)

### Seen only as search extracts or summaries, not opened
- Kent Beck, Tidy First?, chapter list and "Guard Clauses" (oreilly.com)
- Steve McConnell, Code Complete, 2nd edition: reader summaries only
- Boswell and Foucher, The Art of Readable Code: table of contents and reader summaries only
- Robert C. Martin, Clean Code: reader summaries, and the passages quoted in the debate and in the critique above
- Muñoz Barón, Wyrich and Wagner, "An Empirical Validation of Cognitive Complexity as a Measure of Source Code Understandability" (arxiv.org/abs/2007.12520)
- Hofmeister, Siegmund and Holt, "Shorter Identifier Names Take Longer to Comprehend" (se.cs.uni-saarland.de)
- Cates, Yunik and Feitelson, "Does Code Structure Affect Comprehension? On Using and Naming Intermediate Variables" (arxiv.org/abs/2103.11008)
- Chowdhury, Uddin and Holmes, "An Empirical Study on Maintainable Method Size in Java" (arxiv.org/abs/2205.01842)
- Arnaoudova, Di Penta and Antoniol, "Linguistic antipatterns: what they are and how developers perceive them" (publications.polymtl.ca/34761)
- Wen, Nagy, Bavota and Lanza, 2019 study of code and comment inconsistencies (inf.usi.ch)

### Known but not opened
- qntm, "It's probably time to stop recommending Clean Code" (qntm.org/clean): the site is blocked here
- G. Ann Campbell, "Cognitive Complexity", the SonarSource paper: blocked here, so the counting rules come from PMD's description of it
- Martin Fowler, Refactoring, 2nd edition, and refactoring.com/catalog: blocked here
- Hunt and Thomas, The Pragmatic Programmer; Kent Beck, Implementation Patterns; Joshua Bloch, Effective Java; Bertrand Meyer, Object-Oriented Software Construction
