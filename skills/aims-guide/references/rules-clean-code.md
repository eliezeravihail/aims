# Clean code inside a file: rules to check

These rules cover what a reader meets inside one file or one signature: state and side effects, errors, names, functions, conditions, comments, variables and tests. They hold for any mainstream language, the language's own convention wins where a rule says so, and generated or third-party code is not checked.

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
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md) (both object to a write hidden behind an `is...` name). bugzmanov, [critique of Clean Code, "Have No Side Effects"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_36.md). McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Avoid Side Effects".

### C2 Access to another object's private member
**Rule.** Do not read, write or call a private or protected member of another object. Use its public interface, or add what is missing to that interface.
**Violation.** `other._field`, `other._method()` or a name-mangled `other._Class__field`, where `other` is not `self`, `cls`, `this` or `super()`. Reflection used to open a private member (`setAccessible(true)`, `getattr(x, "_y")`). In a design: a step or link that relies on another object's private part.
**Not a violation.** Another instance of the same class, inside that class (equality, copy, factory methods). A subclass using a member meant for subclasses. Names that carry an underscore but are documented as public, such as `_asdict` and `_replace` on a Python named tuple. Dunder methods. A test reading an internal constant of its own module, which Google allows. In Go and Rust, access that the package or module rules permit.
**Fix.** Move the behaviour to the owner (Move Function), or publish a narrow method that expresses the need. Do not just make the field public.
**Example.**
```python
# bad
if library._loans[book.id].due < today: ...
# good
if library.is_overdue(book.id, today): ...
```
**Applies to.** both
**Severity.** high
**Source.** Ruff, [private-member-access SLF001](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_self/rules/private_member_access.rs). Pylint, [Pylint checker features](https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/user_guide/checkers/features.rst), `protected-access` W0212. SonarSource, [Sonar S3011](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3011.html). [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), "Designing for Inheritance". [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.16.2.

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
**Not a violation.** Real state that outlives the call. Builders, parsers and iterators, whose progress is their state. An enforced order, where calling too early raises a clear error.
**Fix.** Turn the field into a parameter and a return value. The class-level view of the same thing is the Temporary Field smell: report it once.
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
**Violation.** `raise Exception(...)` or `throw new RuntimeException(...)`. No message, or a message such as "error" or "invalid input" with no value. Inside a catch block, a new error raised without the caught one attached. A Python `assert` used to check a caller's input: assertions can be switched off.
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
**Source.** [Sonar S112](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S112.html). PMD, [PMD best-practice rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml), PreserveStackTrace. [Ruff raise-without-from B904](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_bugbear/rules/raise_without_from_inside_except.rs). [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 2.4.4 and 3.10.2. [PEP 8](https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst), exception chaining.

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
**Not a violation.** Different words for truly different things (`fetch` for a remote call, `get` for a local read). Two forms of one value in one scope (`limit_raw` and `limit`). Names set by an outside interface. Whatever the language's own guide requires: PEP 8, gofmt and Go style, Java camel case.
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
**Source.** McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Use the same vocabulary" and "Don't add unneeded context". [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), NL.5. [Google Go Style Decisions](https://raw.githubusercontent.com/google/styleguide/gh-pages/go/decisions.md), "Variable name vs. type". [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Naming".

## Functions and signatures

### C15 One logical operation
**Rule.** A function does one thing that can be stated in one plain sentence, and its steps sit at a similar level of detail.
**Violation.** At least one of these. (a) An honest one-sentence description needs "and" between unrelated jobs, for example reading input, computing a price and sending mail. (b) The body splits into blocks, each under its own heading comment, that share few variables. (c) High-level calls are mixed with low-level detail of another matter, such as string slicing beside `place_order()`. Name the separate jobs in the report.
**Not a violation.** A coordinating function that only calls named steps in order. Steps that belong together, such as lock, act, unlock. Several lines serving one result. Length by itself: that is C16.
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
**Source.** [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), F.1 and F.2. McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Functions should only be one level of abstraction". Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Method Length", with Ousterhout's objections to the rule.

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
**Violation.** A private function called from one place that meets one of these. (a) It only passes its arguments on, or its body says no more than its name. (b) It works only under a condition set up by its caller, and nothing says so. (c) Its effect must be known to follow the caller, but the name hides it. Also: a chain of three or more one-use helpers the reader must open together to follow one calculation.
**Not a violation.** A short function with a meaningful name used in several places. A one-use helper that hides real detail behind a simple signature. A named predicate for a complex condition (C24). Short methods an interface or framework requires.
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
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Method Length": both agree that code can be split too far. bugzmanov, [critique of Clean Code, "Small!"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_31.md).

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
**Violation.** A boolean parameter tested in the body to run one of two different paths. Or a call with a bare `true`, `false`, `None` or `null` whose meaning cannot be read there: `ship(order, True, False)`.
**Not a violation.** A boolean that is simply data to store or show (`set_visible(True)`, `Member(active=True)`). A flag that must be passed by name (`sort(items, reverse=True)`, a keyword-only argument), if both paths share most of the code. A private function whose flag comes from a value the caller already holds and passes on.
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
**Source.** [Sonar S2301](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2301.html). Ruff, [boolean-type-hint-positional-argument FBT001](https://raw.githubusercontent.com/astral-sh/ruff/0.6.0/crates/ruff_linter/src/rules/flake8_boolean_trap/rules/boolean_type_hint_positional_argument.rs). [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Function Argument Comments". McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md). Fowler, "Flag Argument" (search extract). A critic's limit on the rule: [critique of Clean Code, "Function Arguments"](https://raw.githubusercontent.com/bugzmanov/cleancode-critique/main/src/chapter_35.md).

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

### C26 Magic literal
**Rule.** Give a name to a number or string whose meaning is not plain where it stands.
**Violation.** A literal used in a comparison, a calculation or a call, where the reader must guess what it stands for (`if age >= 67`, `status == "X3"`). The same special value written in two or more places.
**Not a violation.** `0`, `1`, `-1`, `""`, `true` and `false` in their usual roles. A literal explained by its argument name (`retries=3`) or by being assigned to a constant. Exact arithmetic everybody knows (`/ 2` for a half, `* 100` for a percentage). Literals in tests that are the example itself. A constant that only repeats the value (`SEVEN = 7`) does not fix anything.
**Fix.** Replace Magic Literal with a constant named for its meaning. For a closed set of codes, use an enum.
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

## Comments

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
**Violation.** For an interface: a public function whose side effects, preconditions, meaning of null, units, order of results or errors raised are not obvious and not stated. For an implementation: a workaround, a deliberate oddity, a regular expression beyond the simple, a chosen limit or an unusual algorithm with no word of explanation. Name the question the reader is left with: no question, no violation.
**Not a violation.** A small function whose name, types and parameters answer everything. A precondition that the first lines of a short body check, and that no caller got wrong. Accessors, overrides whose base is documented, tests with a descriptive name. A missing docstring by itself.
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
**Severity.** medium, high for an unstated side effect or precondition
**Source.** Ousterhout and Martin, [A Philosophy of Software Design vs Clean Code (debate)](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md), "Comments". [Google Python Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/pyguide.md), 3.8.3 and 3.8.5. [Google C++ Style Guide](https://raw.githubusercontent.com/google/styleguide/gh-pages/cppguide.md), "Function Comments" and "Implementation Comments". [C++ Core Guidelines](https://raw.githubusercontent.com/isocpp/CppCoreGuidelines/master/CppCoreGuidelines.md), NL.2.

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

## Variables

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

## Tests

### C32 Test that cannot fail
**Rule.** Every test checks an outcome, and would fail if the behaviour it names were broken.
**Violation.** A test with no assertion or expected error. An assertion that is always true (`assert result == result`, `assert True`). An assertion inside a `catch` or an `if` that may never run. An expected value worked out by the same formula as the code under test, or by calling it.
**Not a violation.** A test named as a smoke test ("starts without error"). Assertions made by a shared helper, a mock check or a snapshot tool. An "expects an error" block.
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
**Source.** [Sonar S2699](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2699.html). [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), Unknown Test and Redundant Assertion. PMD, [PMD best-practice rules](https://raw.githubusercontent.com/pmd/pmd/pmd_releases/7.7.0/pmd-java/src/main/resources/category/java/bestpractices.xml), UnitTestShouldIncludeAssert. [Google, What to look for in a code review](https://raw.githubusercontent.com/google/eng-practices/master/review/reviewer/looking-for.md), "Tests". [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Don't Put Logic in Tests".

### C33 Logic in a test
**Rule.** Write tests as straight lines. Keep branches, loops and calculations out of them.
**Violation.** `if`, `switch`, a hand-written loop or `try`/`catch` in a test body or in the helper that asserts. An expected value built by joining strings or by arithmetic. A fixed `sleep` used to wait.
**Not a violation.** The framework's parameterised or table-driven tests, including the Go loop over a table of cases. A loop that builds plain input data. Property-based tests. The framework's own form for expected errors.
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
**Source.** [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Don't Put Logic in Tests". [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), Conditional Test Logic and Sleepy Test. [Sonar S2925](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S2925.html).

### C34 One behaviour per test, named after it
**Rule.** A test covers one behaviour, and its name states the situation and the expected result.
**Violation.** Several rounds of acting and asserting on unrelated behaviours in one test. A name with "and" joining two outcomes. A name that gives only the method (`test_update`) or a number (`test_2`). One test for a whole method with many cases inside.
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
**Source.** [Software Engineering at Google, chapter 12, Unit Testing](https://raw.githubusercontent.com/abseil/abseil.github.io/master/resources/swe-book/html/ch12.html), "Test Behaviors, Not Methods" and "Name tests after the behavior being tested". [TestSmells.org, Test Smell Types](https://raw.githubusercontent.com/TestSmells/testsmells.github.io/master/pages/testsmells.html), Eager Test. [Sonar S5961](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S5961.html). McDermott, [Clean Code JavaScript (an adaptation of the book)](https://raw.githubusercontent.com/ryanmcdermott/clean-code-javascript/master/README.md), "Single concept per test".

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

## Where the sources disagree

- **How short a function should be (C15, C16, C17).** Clean Code wants functions of a few lines and says that a block should be about one line. Ousterhout, bugzmanov and Google's guides do not accept a small fixed size. In their written debate Martin agrees that code can be split too far. Tool limits run from 50 to 60 lines, while one study of Java suggests 24. Side taken: a limit at 60, a second look at 40, no reward for very short functions, and a rule against splitting too far.
- **Whether comments are a failure (C28, C29).** Clean Code treats a comment as a failure to express something in code. Ousterhout holds that an interface cannot be complete without comments. Google's guides ask for them on interfaces and on tricky parts. Side taken: a missing contract or reason is a violation, a missing comment as such is not, and an empty comment is a small one.
- **Long names in place of comments (C11, C17).** Martin prefers a long name for a private function. Ousterhout finds a name such as `isLeastRelevantMultipleOfLargerPrimeFactor` harder to read than a short name with a comment. Google ties detail to scope: wider scope, fuller name. Side taken: Google's. There is no violation for length alone.
- **Moving arguments into fields (C5).** Clean Code prefers functions with no arguments and moves a shared value into a field. Its critics answer that this only turns a visible input into hidden shared state. Side taken: the critics'.
- **How many parameters (C18).** ESLint 3, Pylint and Detekt 5, Sonar 7, PMD 10; Clean Code about 3 at most, Code Complete about 7. Side taken: 5, the middle value and the default of two tools.
- **Flag arguments (C19).** Clean Code and Sonar reject them. bugzmanov accepts one where splitting gains nothing, and suggests an enum. Ruff accepts a keyword-only boolean. Fowler avoids them but notes that a tangled body can be hard to split. Side taken: report a boolean that picks a path, accept a named one that shares most of the code.
- **Query and command in one function (C1).** Meyer allows no exception. Fowler keeps `pop`. Many commands usefully return an id or a saved object. Side taken: only a write hidden behind a query name is a violation.
- **Exceptions or error values (C6, C9).** Clean Code prefers exceptions to error codes. Go and Rust return errors as values. Side taken: follow the language. The violation is an error that can be missed.
- **Log and rethrow (C7).** Sonar and Google's Go guide advise against doing both. bugzmanov accepts it where local details would otherwise be lost. Side taken: a low violation, and only when the log adds nothing.
- **Several returns in one function (C21, C23).** Some tools cap them (Detekt 2, Pylint 6). Guard clauses need them, and both Sonar and Google's Go guide recommend that form. Side taken: early returns are fine, and no count is applied.
- **Nesting (C23).** Sonar allows 3 levels, ESLint and Detekt 4, Pylint 5. Side taken: 4.
- **Assertions per test (C34).** PMD's default is one, Sonar's is 25, and Google counts behaviours, not assertions. Side taken: Google's.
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
- [private-member-access SLF001](https://raw.githubusercontent.com/astral-sh/ruff/main/crates/ruff_linter/src/rules/flake8_self/rules/private_member_access.rs)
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
- [Sonar S3011](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3011.html)
- [Sonar S3358](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3358.html)
- [Sonar S3776](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S3776.html)
- [Sonar S5961](https://raw.githubusercontent.com/SonarSource/sonar-java/master/sonar-java-plugin/src/main/resources/org/sonar/l10n/java/rules/java/S5961.html)
- [Sonar S3776 check](https://raw.githubusercontent.com/SonarSource/sonar-java/master/java-checks/src/main/java/org/sonar/java/checks/CognitiveComplexityMethodCheck.java)

### Seen only as search extracts or summaries, not opened
- Martin Fowler, "Flag Argument" (martinfowler.com/bliki/FlagArgument.html) and "Command Query Separation" (martinfowler.com/bliki/CommandQuerySeparation.html)
- Kent Beck, Tidy First?, chapter list and "Guard Clauses" (oreilly.com)
- Steve McConnell, Code Complete, 2nd edition: reader summaries only
- Boswell and Foucher, The Art of Readable Code: table of contents and reader summaries only
- Robert C. Martin, Clean Code: reader summaries, and the passages quoted in the debate and in the critique above
- John Ousterhout, A Philosophy of Software Design: summaries, and his own statements in the debate above
- Muñoz Barón, Wyrich and Wagner, "An Empirical Validation of Cognitive Complexity as a Measure of Source Code Understandability" (arxiv.org/abs/2007.12520)
- Hofmeister, Siegmund and Holt, "Shorter Identifier Names Take Longer to Comprehend" (se.cs.uni-saarland.de)
- Cates, Yunik and Feitelson, "Does Code Structure Affect Comprehension? On Using and Naming Intermediate Variables" (arxiv.org/abs/2103.11008)
- Chowdhury, Uddin and Holmes, "An Empirical Study on Maintainable Method Size in Java" (arxiv.org/abs/2205.01842)
- Arnaoudova, Di Penta and Antoniol, "Linguistic antipatterns: what they are and how developers perceive them" (publications.polymtl.ca/34761)
- Wen, Nagy, Bavota and Lanza, 2019 study of code and comment inconsistencies (inf.usi.ch)

### Known but not opened
- qntm, "It's probably time to stop recommending Clean Code" (qntm.org/clean): the site is blocked here
- G. Ann Campbell, "Cognitive Complexity", the SonarSource paper: blocked here, so the counting rules come from PMD's description of it
- Martin Fowler, Refactoring, 2nd edition, and refactoring.com/catalog: blocked here. The refactoring names in the "Fix" lines are from this catalogue
- Hunt and Thomas, The Pragmatic Programmer; Kent Beck, Implementation Patterns; Joshua Bloch, Effective Java; Bertrand Meyer, Object-Oriented Software Construction
