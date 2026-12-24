# Clean architecture and object design: checkable rules

These rules judge a design or a code base at the level of objects, modules and layers: whether the objects are the right ones, and whether the links between them are few and point the right way. A "link" here is any way one part names another: a field, a parameter or return type, a call, an import, inheritance, or an arrow in a diagram; "core" means the part that holds the business rules.

Sources marked "(search extract)" were read only as text extracted by a search engine, because the site was blocked. All others were opened in full or in the part that was used.

## 1. The right objects

### A1 Anemic Domain Model
**Rule.** Give a domain object the operations that enforce the business rules about its own data. Do not leave it as data that service objects read and change.
**Violation.** The document states a business rule about an object, but the object has only fields, getters and setters, and a `...Service`, `...Manager` or free function carries the rule. Countable form: a domain type with 0 methods and 5 or more fields (DesigniteJava's default for "Broken Modularization").
**Not a violation.** Data transfer objects, events, commands, view models, configuration, database row types. A plain create-read-update-delete area with no rules beyond required fields. A child entity whose rules live in its aggregate root. A design that openly chooses Transaction Script for simple logic. Immutable records with pure functions in the same module, in a functional design.
**Fix.** Move Method onto the object that owns the data; keep the service as a thin coordinator.
**Example.**
```
# bad
class Order: lines, status
class OrderService:
    def cancel(order): if order.status != "shipped": order.status = "cancelled"
# good
class Order:
    def cancel(self): ...   # refuses if shipped
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); T. Sharma, [DesigniteJava default thresholds](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/ThresholdsDTO.java); M. Fowler, [Anemic Domain Model](https://martinfowler.com/bliki/AnemicDomainModel.html) (search extract).

### A2 Information Expert (Tell, Don't Ask)
**Rule.** Put each decision on the object that holds most of the data the decision needs. Callers tell that object what to do; they do not fetch its state and decide for it.
**Violation.** In a flow or signature list, object X reads two or more facts from object Y, decides something about Y, then writes the result back to Y or acts for it. In a design: a method on X whose parameters or inputs are all fields of Y. (The count of two is a working limit for this file, not a published figure.)
**Not a violation.** Reading state to display, report, serialise or map it. A decision that needs data from several objects with no clear owner (see A9). Putting storage or display on the data owner: Larman names this as the case where Expert must give way, because it harms cohesion and coupling. Query methods as such: Fowler warns against removing every getter.
**Fix.** Move Method to the information expert; replace the getter pair with one intention-named operation.
**Example.**
```
# bad
if loan.due_date < today and not loan.returned: loan.fine = 5
# good
loan.charge_if_overdue(today)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Tübingen University, [GRASP slides after Larman](https://handin-ps.informatik.uni-tuebingen.de/teaching/ss18/se/5_grasp.pdf) (search extract); M. Fowler, [Tell Dont Ask](https://martinfowler.com/bliki/TellDontAsk.html) (search extract).

### A3 Irrelevant and agent classes
**Rule.** Every object in the design must hold state, make a decision, or hide something. Remove a class that is really one operation, one attribute, or a go-between.
**Violation.** Any of: (a) a class whose only listed content is one operation named like the class (`PriceCalculator.calculate`) and whose inputs all belong to one other object; (b) an object with no listed responsibility at all; (c) an object that only stands between two others and hands messages on; (d) a class that wraps one plain number or text and adds no rule, unit or format.
**Not a violation.** A stateless domain service whose rule spans several objects (A9). A Strategy, handler or command object where at least two variants are listed or a framework requires the shape. An adapter, which hides a technology. A value object that adds validation, a unit or arithmetic. A made-up helper class with a real, cohesive job (Larman's Pure Fabrication). A plain function: this rule is about classes.
**Fix.** Inline Class, or Move Method to the owner, or make it a function.
**Example.**
```
# bad
class BookingCanceller:
    def cancel(self, booking): booking.status = "cancelled"
# good
booking.cancel()
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** A. Riel's heuristics (3.10 on agent classes; "do not turn an operation into a class") as listed by [University of Bern](https://scg.unibe.ch/teaching/ese/60-design-heuristics) (search extract); Rose-Hulman, [domain model slides after Larman](https://www.rose-hulman.edu/class/csse/csse374-201020-01/SlidePDFs/session03.pdf) (search extract).

### A4 Single Responsibility Principle
**Rule.** A module or object should answer to one actor: one group of people who would ask for it to change.
**Violation.** You can name two different stakeholders, or two unrelated kinds of change, and point to an operation for each on the same object. Typical pairs: business rule and storage, business rule and display format, payroll rule and hours report. A one-line description of the object that needs "and" between unrelated jobs is a hint, not proof: quote both operations.
**Not a violation.** Several operations that keep one invariant or serve one actor. A facade or application service that lists several use cases of one actor. A small object that has two operations. "It could be split" is not evidence.
**Fix.** Extract Class along the actor boundary; keep the shared data in one place that both use.
**Example.**
```
# bad:  Employee.calculate_pay(), Employee.report_hours(), Employee.save()
# good: PayPolicy (finance), HoursReport (operations), EmployeeRepository (storage)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Architectural principles](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); Percival and Gregory, [Architecture Patterns with Python, ch. 8](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_08_events_and_message_bus.asciidoc); R. C. Martin's "one user or stakeholder" wording via [Solid Relevance](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html) and search results on SOLID (search extract).

### A5 God Component
**Rule.** Spread the decisions of the system over its objects. No single object or module should do most of the work while the rest only hold data.
**Violation.** One object appears as the actor in most listed operations or flows (more than half is the working limit of this file), and the others have few or no operations of their own. For one type, DesigniteJava reports 20 or more public methods or 30 or more methods. For a component there is no agreed number: Designite judges by classes or lines of code, Arcan by lines of code.
**Not a violation.** A facade that only forwards to other objects. The entry point or composition root (A19). A system with three or fewer objects. A large module with a small interface and one job (A31).
**Fix.** Extract Class or split the component by responsibility; move decisions to the information expert (A2).
**Example.**
```
# bad:  LibraryManager: lend, return_, fine, search, notify, renew, print_card ...
# good: Loan.renew, Loan.charge_if_overdue, Catalogue.search, Notifier.send
```
**Applies to.** `both`
**Severity.** `high`
**Source.** T. Sharma, [DesigniteJava default thresholds](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/ThresholdsDTO.java) and [Does your architecture smell?](https://speakerdeck.com/tusharma/does-your-architecture-smell) (search extract); Riel's heuristics 3.1 and 3.2 via [Grinnell College](https://rebelsky.cs.grinnell.edu/Courses/CS223/2004F/Handouts/riel-heuristics.html) (search extract).

### A6 Entity
**Rule.** Model a thing as an entity only when it must stay the same thing while its data changes, and then give it an explicit, stable identity.
**Violation.** (a) An object is changed over time or referred to later, but the design names no identifier for it. (b) Two objects of the kind are told apart by fields that can change, such as name or position in a list. (c) An identifier is given to something that is never changed, tracked or referred to by it.
**Not a violation.** A natural key that never changes (ISBN). A child whose identity is only unique inside its aggregate. A database key on a value object's row that the domain never sees. The same thing being an entity in one context and a value in another: an address is a value for a shop and may be an entity for an electricity supplier.
**Fix.** Add an identity assigned at creation, or turn the object into a value object (Change Reference to Value).
**Example.**
```
# bad:  Review(author_name, text)      # edited later, found by author_name
# good: Review(review_id, author_id, text)
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); Percival and Gregory, [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc).

### A7 Value Object
**Rule.** Model a concept that is known only by its content as a value object: no identity, equality by all its fields, and never changed after creation.
**Violation.** An object described as a value, snapshot, event or measurement has a setter, a `change_...` operation, an identifier used for comparison, or a mutable collection inside it.
**Not a violation.** An operation that returns a new value. An entity, which may change. Setters forced by a serialiser and kept out of the public interface. A value that holds a reference to an entity.
**Fix.** Remove Setting Method; make the type frozen; replace the whole value instead of editing it.
**Example.**
```
# bad:  class Money: amount; def add(self, other): self.amount += other.amount
# good: @dataclass(frozen=True)
#       class Money: amount: int; currency: str
#           def plus(self, other) -> "Money": ...
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Implement value objects](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/implement-value-objects.md); Percival and Gregory, [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc).

### A8 Make illegal states unrepresentable
**Rule.** Shape an object's data so that states the domain forbids cannot be written down. Use one state field with a closed list of values, not free text or several fields that must agree.
**Violation.** (a) A status, kind or verdict is typed as free text while the document names its fixed set of values. (b) Two or more flags or optional fields describe one state and some combination is meaningless (`is_paid=false, paid_at=...`). (c) The same fact is stored twice with nothing named that keeps the two equal.
**Not a violation.** Independent flags whose every combination makes sense. An open set of labels chosen by users. Loose types at the edge (requests, database rows) that are turned into strict types on entry. Two linked fields that only one operation can set together. A stored copy that the design names as a cache or a snapshot in time.
**Fix.** Replace Type Code with an enumeration, a union of state types, or a State object; derive the second fact instead of storing it.
**Example.**
```
# bad:  Ticket(status: str, is_closed: bool, close_reason: str | None)
# good: Ticket(state: Open | Closed(reason: CloseReason))
```
**Applies to.** `both`
**Severity.** `high`
**Source.** ABP, [Entity best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/entities.md) (methods that keep linked fields consistent); L. Plant, [Make illegal states unrepresentable](https://spookylukey.github.io/proficient-pythonista/make_illegal_states_unrepresentable.html), and H. Wayne, [Making illegal states unrepresentable](https://buttondown.com/hillelwayne/archive/making-illegal-states-unrepresentable/), both crediting Y. Minsky (search extracts).

### A9 Domain Service
**Rule.** Use a domain service only for a business rule that has no natural home on one entity or value object. Keep it stateless and name it after the domain activity.
**Violation.** (a) The service keeps changing business state between calls. (b) Its operation uses the data of only one object (then it is A1 or A2; report it there). (c) Its operations have generic names such as `process`, `handle` or `update_item`. (d) It returns transport or screen types.
**Not a violation.** Fields for injected collaborators or fixed settings. A plain function instead of a class: Percival and Gregory do exactly this. The suffix `Manager` alone, which ABP recommends.
**Fix.** Move Method to the owner, or Extract Function for the cross-object rule; rename after the activity.
**Example.**
```
# bad:  class Transfer: self.last_from, self.last_to; def process(self) ...
# good: def transfer(source: Account, target: Account, amount: Money): ...
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Percival and Gregory, [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc) and [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc); ABP, [Domain service best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/domain-services.md).

### A10 Thin application layer
**Rule.** The application layer (use cases, handlers, controllers, command line) loads objects, calls them and saves them. It holds no business rule.
**Violation.** A use case, controller, screen or command contains a condition, formula or limit that a domain expert would recognise, for example "at most three open loans", instead of calling the domain. In a design: the rule is written in the description of a use case or endpoint and appears on no domain object.
**Not a violation.** Checks on the request itself (missing field, wrong format), permission checks, transactions, retries, order of steps, mapping. A small area with no domain layer by stated choice.
**Fix.** Move the rule to an entity, value object or domain service; leave the call.
**Example.**
```
# bad
def borrow_endpoint(req): if count_open(req.member) >= 3: return 409
# good
def borrow(member_id, copy_id): members.get(member_id).borrow(copy_id)
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Design a DDD-oriented microservice](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice.md), citing E. Evans; Percival and Gregory, [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc).

### A11 Ubiquitous Language within a Bounded Context
**Rule.** Inside one context, use one term for one concept and one model object for that term. Where the same word means different things to different users, split the model into contexts.
**Violation.** (a) Two names are used for the same concept inside one context (`Customer` and `Client`). (b) One object carries groups of fields that only different users need, and each operation uses only its own group (a `Product` with catalogue, stock and tax fields). (c) A central domain object bears a technical name that appears nowhere in the stated requirements.
**Not a violation.** The same word in two named contexts, each with its own object. The same identifier shared across contexts. Technical names for technical objects such as adapters. An established term of the field next to an everyday word for it, when only one of them names a type. Wording or spelling of names in general, which belongs to the clean-code rules.
**Fix.** Rename to the domain term; split into Bounded Contexts and translate between them.
**Example.**
```
# bad:  Product(sku, photo, price, shelf, stock, tax_class)
# good: catalogue.Product(sku, photo, price)   stock.Product(sku, batches)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); Microsoft, [Identify domain-model boundaries](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/architect-microservice-container-applications/identify-microservice-domain-model-boundaries.md); M. Fowler, [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html) (search extract).

## 2. Direction of links

### A12 The Dependency Rule
**Rule.** Links between layers point only inward, toward the business rules. The core names no user interface, database, framework or network type.
**Violation.** A core object has a field, parameter, return type, base class, annotation or import that belongs to an outer layer or an infrastructure library: a database session, an object-relational base class, an HTTP request, a file path that says where data is stored. Domain types that save themselves (Active Record) count. Quote the name and its layer.
**Not a violation.** Links from outer layers inward. Standard library types and small general-purpose libraries. An outer layer that skips a layer on its way inward, unless the design forbids it (A23). A run-time call outward through an interface the core owns (A13). A small create-read-update-delete application that chose Active Record on purpose.
**Fix.** Dependency inversion with a port and adapter; move the mapping to the storage layer. Guard it with an import-linter `layers` contract or ArchUnit `onionArchitecture()`.
**Example.**
```
# bad:  domain/order.py:  from sqlalchemy.orm import DeclarativeBase
# good: domain/order.py:  class Order: ...
#       storage/order_table.py: maps Order to a table
```
**Applies to.** `both`
**Severity.** `high`
**Source.** ArchUnit, [User guide, Onion Architecture](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc); import-linter 2.18, [layers contract](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz); Microsoft, [Architectural principles, Persistence ignorance](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); R. C. Martin, [excerpt of Clean Architecture](https://www.informit.com/articles/article.aspx?p=2832399) (search extract).

### A13 Dependency Inversion Principle (ports owned by the core)
**Rule.** When the core needs something from outside, the core declares an interface in its own terms, and the outer layer implements it.
**Violation.** (a) A business object calls a concrete database, mail, clock or network class directly. (b) The interface exists but is declared in the adapter's module, so the core must import that module. (c) The interface speaks the technology's language: `run_sql(query)`, `send_smtp(...)`, a returned table row or an open query object.
**Not a violation.** A direct link to a stable type (standard library, value objects, another class of the same layer). In a dynamically typed language, a duck-typed port with no declared interface class. A port kept in the same file as its adapter, if the core does not import that file; Percival and Gregory do keep them together and say so.
**Fix.** Extract Interface, move it to the client's side, rename by purpose.
**Example.**
```
# bad:  class Checkout: def __init__(self): self.mail = SmtpClient("smtp.shop")
# good: class Checkout: def __init__(self, receipts: ReceiptSender): ...
#       class SmtpReceiptSender(ReceiptSender): ...   # outer layer
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Percival and Gregory, [ch. 2](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_02_repository.asciidoc); Microsoft, [Architectural principles](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md) and [Infrastructure persistence layer](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design.md); ABP, [Repository best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/repositories.md); J. M. Garrido de Paz, [Hexagonal architecture](https://jmgarridopaz.github.io/content/hexagonalarchitecture) (search extract).

### A14 Simple data across boundaries
**Rule.** Pass plain data shaped for the receiver across a layer or context boundary. Do not pass live domain entities out, or framework and storage structures in.
**Violation.** A web, command-line or public interface operation accepts or returns an entity itself. A core operation accepts a request object, a database row, or parsed JSON as an untyped dictionary.
**Not a violation.** Returning an identifier or an immutable value object. Passing entities between the application layer and the domain, or between a repository and the domain. A one-layer tool where an extra copy of each type would add nothing.
**Fix.** Introduce a data transfer object or view model, with an explicit mapping at the edge.
**Example.**
```
# bad:  GET /members/7  -> Member           # entity, with all its fields
# good: GET /members/7  -> MemberView(id, display_name)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Design a DDD-oriented microservice](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice.md); ABP, [Application service best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/application-services.md); R. C. Martin, [excerpt of Clean Architecture](https://www.informit.com/articles/article.aspx?p=2832399) (search extract).

### A15 Acyclic Dependencies Principle
**Rule.** The links between modules, packages or components form no cycle, direct or indirect.
**Violation.** Following links from a module leads back to it. Write the full path as evidence: `orders -> billing -> customers -> orders`. The tolerated number is zero.
**Not a violation.** Objects inside one small module that know each other (for two objects, see A16). A type hierarchy declared as one closed set in one file. An event returned at run time where the sender does not name the receiver. Compile-time links only: a callback through an interface the caller owns is not a cycle.
**Fix.** Invert one link (dependency inversion), move the shared part to a new module, or merge the modules if they always change together. Guard with ArchUnit `beFreeOfCycles()` or import-linter `acyclic_siblings`.
**Example.**
```
# bad:  orders imports billing; billing imports orders
# good: billing imports orders; orders raises OrderPlaced
```
**Applies to.** `both`
**Severity.** `high`
**Source.** ArchUnit, [User guide, Slices](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc); import-linter 2.18, [acyclic siblings contract](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz); [Acyclic dependencies principle](https://en.wikipedia.org/wiki/Acyclic_dependencies_principle) (search extract); SonarSource, [rule S7091](https://rules.sonarsource.com/java/RSPEC-7091) (search extract).

### A16 One traversal direction per association
**Rule.** Let a link between two objects run one way, unless a stated use needs both. Drop a link that no operation uses.
**Violation.** (a) A holds B and B holds A, or a two-headed arrow, and no operation is listed that needs the return trip. (b) A child or part holds a reference to its container. (c) A link or field that appears in no operation, query or rule in the document.
**Not a violation.** Both directions where the document names an operation for each and says which side keeps them in step. A back link by identifier stored only for lookup. A parent pointer in a tree that must be walked upward.
**Fix.** Change Bidirectional Association to Unidirectional; replace the return trip by a query; remove the unused link.
**Example.**
```
# bad:  Library.books: list[Book];  Book.library: Library   # no use named
# good: Library.books: list[Book]
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Doctrine, [Best practices](https://www.doctrine-project.org/projects/doctrine-orm/en/3.8/reference/best-practices.html) (search extract); reader notes of [E. Evans, Domain-Driven Design, ch. 5](https://www.goodreads.com/notes/18994167-domain-driven-design/26397184-richard-faust/202e1468-56e1-4449-b459-23583aff6eba) (search extract).

### A17 Stable Dependencies Principle
**Rule.** Depend on modules that change less easily than you do. A module that many others use must not lean on one that few use and that changes often.
**Violation.** Count for each module: instability I = outgoing links / (incoming + outgoing). A link from a module with lower I to one with clearly higher I is a candidate; report it when the target is also described as likely to change (screen, vendor, experiment). Arcan reports a package when more than 30% of its links go to less stable ones.
**Not a violation.** A high I by itself: a command line or screen is expected to be near 1. Links to interfaces or to the standard library. Tiny graphs where one link swings the number; with fewer than about five modules, use judgement on volatility only (this file's limit).
**Fix.** Dependency inversion on that link, or split off the part that everyone uses.
**Example.**
```
# bad:  pricing (used by 6) -> promo_experiment (used by 1, changes weekly)
# good: promo_experiment implements pricing.DiscountRule
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** dependency-cruiser, [`moreUnstable`](https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/doc/rules-reference.md), citing R. C. Martin; [Empirical Software Engineering paper on the evolution of architecture smells](https://link.springer.com/content/pdf/10.1007/s10664-022-10132-7.pdf) for Arcan's 30% (search extract).

### A18 Adapters are independent of each other
**Rule.** One adapter does not link to another. They meet only through the core.
**Violation.** The web layer imports the database adapter, the mail adapter calls the web adapter, or two feature modules declared independent import one another.
**Not a violation.** The composition root naming all of them (A19). Two parts of one adapter. Adapters sharing a small technical helper that is not itself an adapter. A read-only query path that goes from screen to storage by a stated decision.
**Fix.** Route the call through a port in the core; move shared code below both. Guard with an import-linter `independence` contract.
**Example.**
```
# bad:  web/orders.py: from storage.postgres import OrderTable
# good: web/orders.py: from app.use_cases import PlaceOrder
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** ArchUnit, [User guide, Onion Architecture](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc); import-linter 2.18, [independence contract](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz); Microsoft, [Common web application architectures](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/common-web-application-architectures.md).

### A19 Composition Root (the Main component)
**Rule.** Choose and create the concrete outer implementations in one place, near the program's start.
**Violation.** A business object or use case creates its own database client, mailer or gateway. The choice of implementation (`if env == "test"`) appears in two or more modules, or in the core.
**Not a violation.** Creating domain objects, values, collections or exceptions anywhere. A factory in the core that creates core objects. One composition root per program (web, worker, command line). Default arguments in a small script.
**Fix.** Constructor injection, with wiring moved to the entry point.
**Example.**
```
# bad:  class RenewLoan: def __init__(self): self.repo = PostgresLoans(URL)
# good: main.py: renew = RenewLoan(PostgresLoans(URL))
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Common web application architectures](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/common-web-application-architectures.md); R. C. Martin, [Clean Architecture ch. 26](https://www.oreilly.com/library/view/clean-architecture-a/9780134494272/ch26.xhtml) (search extract); M. Seemann, [Composition Root location](https://blog.ploeh.dk/2019/06/17/composition-root-location/) (search extract).

## 3. Few links

### A20 Law of Demeter
**Rule.** An operation uses its own object, its parameters, what it creates and its own fields. It does not reach through one of these to a stranger behind it.
**Violation.** A path that crosses two or more object borders by getters or fields to reach behaviour or state: `order.customer.wallet.balance`. In a design: a flow step where A acts on C, though A is only linked to B. PMD's default allows one getter on an untrusted value and reports the next.
**Not a violation.** Chains that stay on the same object (builders, fluent queries, string or stream operations). Reading nested plain data: transfer objects, settings, parsed JSON. Elements of a collection you hold. Module paths such as `os.path.join`. PMD itself warns that this check gives many false reports, so name the borders that are crossed.
**Fix.** Hide Delegate, or move the behaviour to the object next to the data (A2).
**Example.**
```
# bad:  if order.customer.wallet.balance >= total: order.customer.wallet.take(total)
# good: order.customer.pay(total)
```
**Applies to.** `both`
**Severity.** `low`
**Source.** PMD 7.0.0, [LawOfDemeter](https://repo1.maven.org/maven2/net/sourceforge/pmd/pmd-java/7.0.0/pmd-java-7.0.0.jar); K. Lieberherr, [Law of Demeter, general formulation](https://www2.ccs.neu.edu/research/demeter/demeter-method/LawOfDemeter/general-formulation.html) (search extract).

### A21 Hub-like dependency and excessive coupling
**Rule.** Keep the number of other parts each part knows small. Above all, avoid a part that many depend on and that itself depends on many.
**Violation.** Count distinct types, not uses. DesigniteJava: 20 or more incoming and 20 or more outgoing. PMD and Checkstyle: more than 20 outgoing alone. In a design with fewer than about 30 objects these limits never fire, so report instead the object that is linked, in and out, to more than half of the others (this file's limit), and list the links.
**Not a violation.** Many incoming links to a value object, identifier or small interface with no outgoing links. The composition root or entry point. Links to standard library types. An application service that names the few objects its use case needs.
**Fix.** Split by the group of clients each part serves; put a narrow interface or an event between the groups.
**Example.**
```
# bad:  Session <-> Cart, User, Payment, Search, Mail, Stock (knows and is known by all)
# good: Cart, Payment and Search each receive UserId
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** T. Sharma, [DesigniteJava ModularizationSmellDetector](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/designSmells/ModularizationSmellDetector.java) and [thresholds](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/ThresholdsDTO.java); PMD, [CouplingBetweenObjects](https://raw.githubusercontent.com/pmd/pmd/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/CouplingBetweenObjectsRule.java); Checkstyle, [ClassFanOutComplexity](https://raw.githubusercontent.com/checkstyle/checkstyle/master/src/main/java/com/puppycrawl/tools/checkstyle/checks/metrics/ClassFanOutComplexityCheck.java).

### A22 Explicit Dependencies Principle
**Rule.** An object shows every collaborator it needs in its constructor or method signature. It fetches none from hidden places.
**Violation.** An object described as using a store, clock, current user or service does not list it as a field or parameter; or it takes a container or registry and looks things up (Service Locator); or it reads or writes a mutable global or singleton. In a design: the text says "saves", "notifies" or "checks the time" and no link shows how.
**Not a violation.** Pure library functions. Loggers. Constants. Framework entry points that must use a container. A design at a stated overview level that leaves out technical links for all objects alike.
**Fix.** Constructor injection; pass the value itself, such as `today`, where that is enough.
**Example.**
```
# bad:  class Invoice: def issue(self): self.date = Clock.instance().now()
# good: class Invoice: def issue(self, today: date): ...
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Architectural principles, Explicit dependencies](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); Packt, Architecting ASP.NET Core Applications, [Service Locator](https://packtpub.com/en-kr/product/architecting-aspnet-core-applications-9781805123385/chapter/dependency-injection-10/section/understanding-the-service-locator-pattern-ch10lvl1sec72) (search extract).

### A23 Use a module through its published interface
**Rule.** Each module or layer states what others may use. Others link only to that.
**Violation.** Code outside a module names one of its private or undeclared parts (`stock._ledger`), or reads its tables or files directly. A layer that the design declares closed is skipped. In a design: a module has several objects, outside links go to its inner ones, and nothing says which are public.
**Not a violation.** Tests of the module's own parts. Links inside the module. Skipping a layer that the design declares open. A one-file module whose names are all public.
**Fix.** Name a public surface (Facade, package exports), route links through it, make the rest private. Guard with import-linter `protected` or `private_modules`, or ArchUnit's exposed packages.
**Example.**
```
# bad:  from stock._ledger import rows
# good: from stock import available
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** ArchUnit, [User guide, Modularization rules](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc); import-linter 2.18, [protected and private modules contracts](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz); PMD 7.0.0, [LoosePackageCoupling](https://repo1.maven.org/maven2/net/sourceforge/pmd/pmd-java/7.0.0/pmd-java-7.0.0.jar).

## 4. Consistency and context boundaries

### A24 Aggregate Root
**Rule.** For each rule that must always hold over several objects, name one object that guards it. All changes to the objects inside go through that root.
**Violation.** (a) The document states a rule over several objects ("no more than ten seats", "a draft with an open objection cannot be approved") and no single object is named that enforces it. (b) A child can be fetched, changed or saved from outside without the root. (c) The root hands out its internal mutable list.
**Not a violation.** Reading children through a read-only view or a separate query. A rule that may be broken for a short time by stated agreement (A27). A rule on the fields of one object, which that object enforces. An area with no rule across objects: it needs no aggregate.
**Fix.** Choose a root, move the changing operation to it, encapsulate the collection.
**Example.**
```
# bad:  booking.seats.append(seat)                 # who checks the limit?
# good: booking.add_seat(seat)                     # Booking refuses the 11th
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md).

### A25 Small aggregates
**Rule.** Put into an aggregate only what must be consistent in the same transaction. Start from the root alone and add a part only when a rule needs it.
**Violation.** An aggregate contains an entity or collection that no stated rule ties to the root. Or a collection inside it grows without limit (all orders of a customer, all posts of a forum) and is loaded with it. Vernon reports about 70% of aggregates in one project as a root with values only; that is one team's experience, not a limit.
**Not a violation.** A parent with several children where a stated total, limit or uniqueness rule covers them. Value objects of any number. Unbounded history kept outside and reached by query.
**Fix.** Split the aggregate; refer to the split part by identity (A26).
**Example.**
```
# bad:  Customer(orders: list[Order], reviews: list[Review])
# good: Customer(...)   Order(customer_id, lines)   Review(customer_id, ...)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** ABP, [Entity best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/entities.md); V. Vernon, [Implementing Domain-Driven Design, InformIT excerpt](https://www.informit.com/articles/article.aspx?p=2020371&seqNum=3) (search extract).

### A26 Reference other aggregates by identity
**Rule.** An aggregate holds the identifier of another aggregate, not the object.
**Violation.** A root or child has a field whose type is another aggregate's root (`Order.customer: Customer`), or an arrow marks it as contained.
**Not a violation.** References inside one aggregate. A root passed as a parameter for one call. A copied value kept on purpose (`Order.shipping_address`). A read model that joins. Reference data that never changes, such as a port or a currency. A design where no aggregates or stored entities exist. Vernon allows exceptions, so a stated reason closes the finding.
**Fix.** Replace the object field with an identifier type; load the other root in the application layer.
**Example.**
```
# bad:  class Loan: member: Member; book: Book
# good: class Loan: member_id: MemberId; isbn: Isbn
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** ABP, [Entity best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/entities.md); Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); V. Vernon, [InformIT excerpt](https://www.informit.com/articles/article.aspx?p=2020371&seqNum=4) (search extract).

### A27 One aggregate per transaction, events between aggregates
**Rule.** One operation changes one aggregate. Changes to others follow from a domain event: a fixed record of something that happened, named in the past tense.
**Violation.** A use case changes two or more aggregates in one step, and the document neither calls that a deliberate choice nor says what happens if the second change fails. An event is named as an order (`SendEmail`), can be changed, or is written by its receiver.
**Not a violation.** Reading several aggregates and changing one. Creating several unrelated aggregates in a set-up or import task. Two aggregates in one transaction by a stated decision: Microsoft calls the question controversial and accepts this choice. A single-user tool where events would add nothing: one plain ordered call with a stated failure outcome is enough.
**Fix.** Raise a domain event and handle it separately, or redraw the aggregate if the rule really spans both.
**Example.**
```
# bad:  place_order(): order.place(); stock.reduce(); points.add()
# good: place_order(): order.place()  -> OrderPlaced
#       on OrderPlaced: stock.reduce()   on OrderPlaced: points.add()
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Domain events](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation.md); Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc) and [ch. 8](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_08_events_and_message_bus.asciidoc); [InfoQ summary of Vernon's rules](https://www.infoq.com/news/2014/12/aggregates-ddd) (search extract).

### A28 One Repository per aggregate root
**Rule.** Where repositories are used, give one to each aggregate root and none to anything else. It takes and returns whole aggregates.
**Violation.** A repository for a child entity or for each table (`OrderLineRepository`). A repository that decides business questions. A repository interface that hands out an open database query to its callers. Two repositories that write the same aggregate.
**Not a violation.** No repository at all: Microsoft calls the pattern optional. Separate read-only query objects. A generic base class behind specific repositories. Named finders such as `overdue_loans(today)`.
**Fix.** Merge the child's repository into the root's; move the rule to the domain; replace the open query with named finders.
**Example.**
```
# bad:  OrderRepository, OrderLineRepository, OrderAddressRepository
# good: OrderRepository.get(order_id) -> Order   # with lines and address
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Infrastructure persistence layer](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design.md); Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); ABP, [Repository best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/repositories.md).

### A29 Contexts meet through a contract, with an Anticorruption Layer where needed
**Rule.** Two bounded contexts, or your system and an outside one, talk through a declared interface or events. Translate the other side's model at the edge.
**Violation.** Two contexts read or write the same tables or files. An outside system's names, codes or types (`stripe_charge_id`, a vendor's status text) appear in core objects. One entity class is imported by several contexts.
**Not a violation.** Sharing an identifier. A small Shared Kernel that both sides agreed to and the document names. Conforming to a published standard. An outside identifier kept as plain data for reference, held at the edge or in one field.
**Fix.** Anticorruption Layer (an adapter that translates), published interface, or integration events.
**Example.**
```
# bad:  shipping reads table sales.orders
# good: shipping handles sales.OrderPaid(order_id, address)
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Architectural principles, Bounded contexts](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md) and [Identify domain-model boundaries](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/architect-microservice-container-applications/identify-microservice-domain-model-boundaries.md); The Open Group, [Strategic patterns](https://pubs.opengroup.org/architecture/o-aa-standard/DDD-strategic-patterns.html) (search extract).

## 5. Hiding and interfaces

### A30 Information Hiding
**Rule.** Give each design decision that may change, and each business rule, one home. Other modules must not need to know it.
**Violation.** The same rule, format, path or list of values is written into two or more modules, so one change means editing both. Or the modules follow the steps of the process (`read`, `parse`, `write`) and two of them share knowledge of one format; Ousterhout calls this temporal decomposition. Name the decision and both places.
**Not a violation.** Equal values that mean different things. Knowing another module's public interface. Steps of a pipeline that each hide their own decision and pass a declared type. A summary in a document that points to the one home.
**Fix.** Move the decision to one module and let others ask it; merge modules split by order of execution.
**Example.**
```
# bad:  Reader knows the CSV columns; Writer knows the CSV columns
# good: OrderFile.load(), OrderFile.save()      # columns known here only
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Architectural principles, DRY and encapsulation](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); D. Parnas, [On the Criteria To Be Used in Decomposing Systems into Modules](https://cse.sc.edu/~mgv/csce330f24/ParnasCriteria.pdf) (search extract); J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign) (search extract).

### A31 Deep modules, no pass-through layers
**Rule.** A module should do much behind a small interface. A layer must offer something different from the layer below it.
**Violation.** Most operations of an object or layer have the same name and the same parameters as those of the one it calls, and nothing is added. Or a user must call several operations in a fixed order, or set internal options, to get one result. Quote the matching pairs of signatures. For whole layers, a rule of thumb linked to the "architecture sinkhole" idea accepts about 20% of requests passing straight through.
**Not a violation.** A forwarding operation that adds a check, a translation, a transaction or a narrower interface. Adapters, decorators, proxies and facades that hide a technology or many parts. One or two forwarding operations on an object that otherwise does real work. Being small.
**Fix.** Inline Class or remove the layer; or merge shallow modules into one with a simpler interface.
**Example.**
```
# bad:  OrderService.find(id) -> OrderManager.find(id) -> OrderStore.find(id)
# good: OrderStore.find(id)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** J. Ousterhout and R. C. Martin, [A Philosophy of Software Design vs Clean Code](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md); J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign) (search extract); [Architecture Sinkhole](https://candost.blog/notes/45a/) for the 20% (search extract).

### A32 Interface Segregation (role interfaces, no ambiguous interface)
**Rule.** Shape an interface around what one kind of client needs. Clients should not depend on operations they do not use.
**Violation.** (a) An interface has two or more kinds of client, and each uses a separate subset of its operations. (b) An implementer must leave some operations empty. (c) The opposite: one general entry such as `handle(action: str, data: dict)` hides which services exist; Garcia and colleagues call this an ambiguous interface.
**Not a violation.** One client that uses only part of a cohesive, small interface. A class with many operations that offers separate interfaces to its clients. A message bus or framework hook that is generic by nature and has typed messages.
**Fix.** Extract Interface per role; replace the general entry with named operations.
**Example.**
```
# bad:  Storage: read, write, delete, backup, rotate_keys   # ReportPage only reads
# good: OrderReader: read       OrderStore: read, write     KeyAdmin: rotate_keys
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** M. Fowler, [Role Interface](https://www.martinfowler.com/bliki/RoleInterface.html) (search extract); N. Medvidovic, [ISR Forum slides](https://isr.uci.edu/events/Research-Forum-2012/slides/Medvidovic-ISRForum.pdf) and Garcia et al., [Toward a Catalogue of Architectural Bad Smells](https://jgarcia.ics.uci.edu/wp-content/uploads/10.1.1.183.9958.pdf) (search extracts).

### A33 Liskov Substitution Principle
**Rule.** Every implementation of an interface or base type keeps the whole promise of that type. A client never needs to know which one it has.
**Violation.** An implementation rejects input the interface allows, returns less than promised, changes state it promised to keep, or answers "not supported". A client asks for the concrete type (`isinstance`, `if kind == ...`) before using the interface.
**Not a violation.** An optional operation that the interface itself declares as optional. Different speed or cost. Test doubles that keep the contract. Matching over a closed set of data variants, which is not substitution. An abstract base operation left for subclasses.
**Fix.** Split the interface (A32), weaken its promise, or replace inheritance with delegation.
**Example.**
```
# bad:  class ReadOnlyStore(Store): def save(self, x): raise NotImplementedError
# good: class ReadOnlyStore(Reader): ...     # Reader has no save
```
**Applies to.** `both`
**Severity.** `high`
**Source.** [Liskov substitution principle](https://en.wikipedia.org/wiki/Liskov_substitution_principle), with B. Liskov and J. Wing, [A Behavioral Notion of Subtyping](https://www.cs.columbia.edu/~wing/publications/LiskovWing94.pdf) (search extracts).

### A34 Open-Closed Principle (one home for the list of variants)
**Rule.** Where the document says variants exist or will be added, a new variant should mean adding a part, not editing several. The full list of variants is known in at most one place (Meyer's Single Choice).
**Violation.** The document names two or more current variants, or an announced one, and the choice between them appears in two or more objects. Or a central rule object must be edited for each new variant that the document promises.
**Not a violation.** One branch in one place: that one place is what Single Choice allows. A closed set that will not grow. Variation that nobody has asked for (A35). Exhaustive matching over a closed type in a functional style, where the compiler lists the places to edit.
**Fix.** Replace Conditional with Polymorphism, Strategy, or a registry in one module.
**Example.**
```
# bad:  Invoice, Email and Report each contain: if carrier == "post": ...
# good: Carrier.price(parcel), Carrier.label(parcel); one table of carriers
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Domain events, on Open/Closed](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation.md); [Single Choice Principle](https://c2wiki.gothdyke.mom/SingleChoicePrinciple.html), copy of the community wiki (search extract).

### A35 Needless abstraction
**Rule.** Add an interface, layer or extension point only for a named reason: a boundary to the outside, a second implementation, or a broken cycle.
**Violation.** An interface that copies one class's public operations, has one implementation, sits inside one layer, and has no stated reason. A plug-in point, base class or generic parameter with one user and no planned second one in the document.
**Not a violation.** A port between the core and storage, network, clock or a vendor, even with one production adapter: a test double is a second implementation. An interface that exists to break a cycle (A15) or invert a link (A13). A published interface for other teams.
**Fix.** Inline the interface into the class (Collapse Hierarchy); extract it again when the second case arrives.
**Example.**
```
# bad:  IPriceRounder <- PriceRounder            # both in the domain, pure arithmetic
# good: def round_price(amount: Money) -> Money
```
**Applies to.** `both`
**Severity.** `low`
**Source.** ABP, [Domain service best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/domain-services.md); M. Seemann, [Interfaces are not abstractions](https://blog.ploeh.dk/2010/12/02/Interfacesarenotabstractions) and [Towards better abstractions](https://blog.ploeh.dk/2010/12/03/Towardsbetterabstractions/) (search extracts).

## Where the sources disagree

- **Rich or anemic model.** Fowler calls data-only domain objects an anti-pattern. Microsoft says it depends: for simple data entry they are fine. Side taken: a violation only where the document states business rules (A1).
- **Tell, Don't Ask.** The strict form wants no queries. Fowler values keeping data and behaviour together but warns against removing every getter. Side taken: report a misplaced decision, not a getter (A2).
- **Law of Demeter.** Lieberherr's page points to a study that links violations to defects, and says the form that matters cannot be decided by reading code. PMD warns that its own check gives many false reports. Side taken: keep the rule, severity low, and require the crossed borders to be named (A20).
- **What "single responsibility" means.** Martin moved from "one reason to change" to "one actor". Dan North calls the principle pointlessly vague. Side taken: the actor form, and only with two quoted operations (A4).
- **Small or deep.** Martin favours splitting into many small units; Ousterhout says too much splitting gives shallow, entangled ones. Their published exchange is mostly about methods. Side taken at module level: judge the interface against what it hides, never size alone (A5, A31).
- **An interface with one implementation.** Seemann reads it as a sign of a weak abstraction. Others defend it for testing and decoupling. Side taken: fine at an outer boundary, doubtful inside a layer (A13, A35).
- **Repositories.** Percival and Gregory and ABP build on them. Microsoft calls them optional and prints Jimmy Bogard's objection that they hide useful storage features. ABP also bans generic repository interfaces in application code, while Microsoft shows a generic base. Side taken: optional, but one per root when used (A28).
- **One aggregate per transaction.** Vernon's rule is firm. Microsoft presents both one transaction and eventual consistency as valid choices. Side taken: report only an undeclared double change (A27).
- **Strict or open layers.** The traditional scheme forbids skipping a layer; onion and clean architecture only fix the direction. Side taken: direction always, skipping only where the design declares closed layers (A12, A23).
- **Where ports live.** Microsoft and ABP put repository interfaces in the domain layer. Percival and Gregory often keep port and adapter in one file. Side taken: what counts is that the core does not import the technology (A13).
- **Folders by layer or by feature.** Simon Brown and many blog authors prefer feature or component; others layer first. No rule is given, because either can satisfy the link rules.
- **Limits.** Published coupling limits differ: 20 in PMD, Checkstyle and DesigniteJava, 95 for a type in Microsoft's CA1506. No agreed number exists for a god component. The numbers marked as this file's own or working limit are meant for small designs and have no published authority.

## Sources

### Opened (whole page, or the part used)
- Microsoft, .NET architecture guides, source text: [Design a DDD-oriented microservice](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice.md); [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); [Implement value objects](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/implement-value-objects.md); [Infrastructure persistence layer](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design.md); [Domain events](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation.md); [Common web application architectures](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/common-web-application-architectures.md); [Architectural principles](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); [Identify domain-model boundaries](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/architect-microservice-container-applications/identify-microservice-domain-model-boundaries.md)
- H. Percival and B. Gregory, Architecture Patterns with Python, authors' repository: [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc); [ch. 2](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_02_repository.asciidoc); [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc); [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); [ch. 8](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_08_events_and_message_bus.asciidoc)
- J. Ousterhout and R. C. Martin, [A Philosophy of Software Design vs Clean Code](https://raw.githubusercontent.com/johnousterhout/aposd-vs-clean-code/main/README.md)
- ABP Framework best practices: [Entities](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/entities.md); [Repositories](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/repositories.md); [Domain services](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/domain-services.md); [Application services](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/application-services.md)
- ArchUnit, [User guide, The Library API](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc)
- import-linter 2.18, [source package with contract documentation](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz) (`docs/contract_types/`: layers, independence, acyclic siblings, protected, forbidden, private modules)
- dependency-cruiser, [Rules reference](https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/doc/rules-reference.md)
- PMD 7.0.0, [Java rule set, `category/java/design.xml`](https://repo1.maven.org/maven2/net/sourceforge/pmd/pmd-java/7.0.0/pmd-java-7.0.0.jar); [CouplingBetweenObjects source](https://raw.githubusercontent.com/pmd/pmd/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/CouplingBetweenObjectsRule.java)
- Checkstyle, [ClassFanOutComplexityCheck source](https://raw.githubusercontent.com/checkstyle/checkstyle/master/src/main/java/com/puppycrawl/tools/checkstyle/checks/metrics/ClassFanOutComplexityCheck.java)
- DesigniteJava: [default thresholds](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/ThresholdsDTO.java); [ModularizationSmellDetector](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/designSmells/ModularizationSmellDetector.java); [README](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/README.md)

### Read only as search extracts (site blocked)
- M. Fowler: [Anemic Domain Model](https://martinfowler.com/bliki/AnemicDomainModel.html); [Tell Dont Ask](https://martinfowler.com/bliki/TellDontAsk.html); [Getter Eradicator](https://martinfowler.com/bliki/GetterEradicator.html); [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html); [Role Interface](https://www.martinfowler.com/bliki/RoleInterface.html); [Header Interface](https://martinfowler.com/bliki/HeaderInterface.html)
- R. C. Martin: [Clean Architecture excerpt](https://www.informit.com/articles/article.aspx?p=2832399); [ch. 26, The Main Component](https://www.oreilly.com/library/view/clean-architecture-a/9780134494272/ch26.xhtml); [Solid Relevance](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html)
- D. North, [Why Every Element of SOLID is Wrong](https://speakerdeck.com/tastapod/why-every-element-of-solid-is-wrong)
- V. Vernon, Implementing Domain-Driven Design, [excerpt 3](https://www.informit.com/articles/article.aspx?p=2020371&seqNum=3) and [excerpt 4](https://www.informit.com/articles/article.aspx?p=2020371&seqNum=4); [InfoQ on aggregates](https://www.infoq.com/news/2014/12/aggregates-ddd)
- E. Evans, Domain-Driven Design ch. 5 through [reader notes](https://www.goodreads.com/notes/18994167-domain-driven-design/26397184-richard-faust/202e1468-56e1-4449-b459-23583aff6eba); Doctrine, [Best practices](https://www.doctrine-project.org/projects/doctrine-orm/en/3.8/reference/best-practices.html)
- D. Parnas, [On the Criteria](https://cse.sc.edu/~mgv/csce330f24/ParnasCriteria.pdf); J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign)
- K. Lieberherr, [Law of Demeter](https://www2.ccs.neu.edu/research/demeter/demeter-method/LawOfDemeter/general-formulation.html)
- C. Larman's GRASP through [Tübingen slides](https://handin-ps.informatik.uni-tuebingen.de/teaching/ss18/se/5_grasp.pdf) and [Rose-Hulman slides](https://www.rose-hulman.edu/class/csse/csse374-201020-01/SlidePDFs/session03.pdf); A. Riel's heuristics through [Bern](https://scg.unibe.ch/teaching/ese/60-design-heuristics) and [Grinnell](https://rebelsky.cs.grinnell.edu/Courses/CS223/2004F/Handouts/riel-heuristics.html)
- Architecture smells: [Garcia et al.](https://jgarcia.ics.uci.edu/wp-content/uploads/10.1.1.183.9958.pdf); [Medvidovic slides](https://isr.uci.edu/events/Research-Forum-2012/slides/Medvidovic-ISRForum.pdf); [smell evolution study](https://link.springer.com/content/pdf/10.1007/s10664-022-10132-7.pdf); [Arcelli Fontana et al. on Arcan](https://boa.unimib.it/bitstream/10281/155470/1/PID4705339.pdf); [Sharma, Does your architecture smell?](https://speakerdeck.com/tusharma/does-your-architecture-smell)
- M. Seemann: [Interfaces are not abstractions](https://blog.ploeh.dk/2010/12/02/Interfacesarenotabstractions); [Towards better abstractions](https://blog.ploeh.dk/2010/12/03/Towardsbetterabstractions/); [Composition Root location](https://blog.ploeh.dk/2019/06/17/composition-root-location/)
- S. Brown, [Package by component](https://dzone.com/articles/package-component-and)
- J. M. Garrido de Paz, [Hexagonal architecture](https://jmgarridopaz.github.io/content/hexagonalarchitecture); The Open Group, [DDD strategic patterns](https://pubs.opengroup.org/architecture/o-aa-standard/DDD-strategic-patterns.html); [Architecture Sinkhole](https://candost.blog/notes/45a/)
- L. Plant, [Make illegal states unrepresentable](https://spookylukey.github.io/proficient-pythonista/make_illegal_states_unrepresentable.html); H. Wayne, [Making illegal states unrepresentable](https://buttondown.com/hillelwayne/archive/making-illegal-states-unrepresentable/)
- [Acyclic dependencies principle](https://en.wikipedia.org/wiki/Acyclic_dependencies_principle); [Liskov substitution principle](https://en.wikipedia.org/wiki/Liskov_substitution_principle); [Liskov and Wing](https://www.cs.columbia.edu/~wing/publications/LiskovWing94.pdf); [Single Choice Principle](https://c2wiki.gothdyke.mom/SingleChoicePrinciple.html); [Packt on Service Locator](https://packtpub.com/en-kr/product/architecting-aspnet-core-applications-9781805123385/chapter/dependency-injection-10/section/understanding-the-service-locator-pattern-ch10lvl1sec72)
- SonarSource, [S7091](https://rules.sonarsource.com/java/RSPEC-7091); Microsoft, [CA1506](https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1506)

### Known but not opened
- R. C. Martin, [The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html) (2012 post); A. Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/); J. Palermo, [The Onion Architecture](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/); all blocked
- E. Evans, [DDD Reference](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf); V. Vernon, [Effective Aggregate Design, parts 1 to 3](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf); blocked
- Books: E. Evans, Domain-Driven Design; V. Vernon, Implementing Domain-Driven Design; M. Fowler, Patterns of Enterprise Application Architecture; F. Buschmann et al., Pattern-Oriented Software Architecture vol. 1; J. Ousterhout, A Philosophy of Software Design; R. Wirfs-Brock and A. McKean, Object Design; C. Larman, Applying UML and Patterns; A. Riel, Object-Oriented Design Heuristics; B. Meyer, Object-Oriented Software Construction; M. Richards and N. Ford, Fundamentals of Software Architecture; J. Lakos, Large-Scale C++ Software Design
- NDepend documentation
