# Clean architecture: checkable rules

These rules judge a design or a code base at the level of the domain model, modules and layers: whether the model has the right objects, whether the links between parts are few and point the right way, and whether each decision and each consistency rule has one home. A "link" here is any way one part names another: a field, a parameter or return type, a call, an import, inheritance, or an arrow in a diagram; "core" means the part that holds the business rules.

Neighbours. The O rules (`rules-objects.md`) own how one object is built and used: levels of abstraction, encapsulation, behaviour kept with its data, substitution, the shape of an interface, and when a type is worth making. The S rules (`rules-code-smells.md`) own signs of decay such as duplication and large classes. The C rules (`rules-clean-code.md`) own function bodies, names, errors, comments and tests. If you hold both files and a rule here and an O rule fit the same fault, report the O rule only, unless it names another owner.

The numbers A1, A2, A3, A31, A32, A33 and A35 are retired and are not used again.

Sources marked "(search extract)" were read only as text extracted by a search engine, because the site was blocked. All others were opened in full or in the part that was used.

## 1. The right objects

### A4 Single Responsibility Principle
**Rule.** A module or object should have one reason to change. To test it, ask who would request each change: two different groups of people usually mean two reasons.
**Violation.** You can name two different stakeholders, or two unrelated kinds of change, and point to an operation for each on the same object. Typical pairs: business rule and storage, business rule and display format, payroll rule and hours report. A one-line description of the object that needs "and" or "then" between unrelated jobs is a hint, not proof: quote both operations.
**Not a violation.** Several operations that keep one invariant or serve one actor. A facade or application service that lists several use cases of one actor. A small object that has two operations. "It could be split" is not evidence.
**Fix.** Extract Class along the actor boundary; keep the shared data in one place that both use.
**Example.**
```
# bad:  Employee.calculate_pay(), Employee.report_hours(), Employee.save()
# good: PayPolicy (finance), HoursReport (operations), EmployeeRepository (storage)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** R. C. Martin, [The Single Responsibility Principle](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_76/README.md) (one reason to change; the example is his); Percival and Gregory, [Architecture Patterns with Python, ch. 8](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_08_events_and_message_bus.asciidoc) (the "then/and" sign, given as a hint); Microsoft, [Architectural principles](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); the test by actor is from Martin's later wording, via [Solid Relevance](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html) and search results on SOLID (search extract).

### A5 God Component
**Rule.** Spread the decisions of the system over its objects. No single object or module should do most of the work while the rest only hold data.
**Violation.** One object appears as the actor in most listed operations or flows (more than half is the working limit of this file), and the others have few or no operations of their own. For one type, DesigniteJava reports 20 or more public methods or 30 or more methods. For a component there is no agreed number: Designite judges by classes or lines of code, Arcan by lines of code.
**Not a violation.** A facade that only forwards to other objects. The entry point or composition root (A19). A system with three or fewer objects. A large module with a small interface and one job (O11).
**Fix.** Extract Class or split the component by responsibility; move decisions to the object that holds the data (O22).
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
**Violation.** (a) An object is changed over time or referred to later, but the design names no identifier for it. (b) Two objects of the kind are told apart by fields that can change, such as name or position in a list. (c) An identifier is given to something that is never changed, tracked or referred to by it. (d) In code, the entity's equality or hash uses fields that can change, or its identity field can be reassigned.
**Not a violation.** A natural key that never changes (ISBN). A child whose identity is only unique inside its aggregate. A database key on a value object's row that the domain never sees. The same thing being an entity in one context and a value in another: an address is a value for a shop and may be an entity for an electricity supplier. An entity that defines no equality of its own, where nothing compares two copies of it.
**Fix.** Add an identity assigned at creation, or turn the object into a value object (Change Reference to Value).
**Example.**
```
# bad:  Review(author_name, text)      # edited later, found by author_name
# good: Review(review_id, author_id, text)
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); Percival and Gregory, [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc). M. Fowler, [Value Object](https://martinfowler.com/bliki/ValueObject.html), on the address.

### A7 Value Object
**Rule.** Model a concept that is known only by its content as a value object: no identity, equality by all its fields, and never changed after creation.
**Violation.** An object described as a value, snapshot, event or measurement has a setter, a `change_...` operation, an identifier used for comparison, or a mutable collection inside it. Or two of them with equal content count as different: a class compared with `==`, or searched for in a collection, that defines no equality in a language that compares references by default.
**Not a violation.** An operation that returns a new value. An entity, which may change. Setters forced by a serialiser and kept out of the public interface. A value that holds a reference to an entity. A type the language copies on every assignment, such as a C# struct. An entity that happens to be immutable: it is still compared by its identifier.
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
**Source.** Microsoft, [Implement value objects](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/implement-value-objects.md); Percival and Gregory, [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc). M. Fowler, [Value Object](https://martinfowler.com/bliki/ValueObject.html).

### A8 Make illegal states unrepresentable
**Rule.** Shape an object's data so that states the domain forbids cannot be written down. Use one state field with a closed list of values, not free text or several fields that must agree.
**Violation.** (a) Two or more flags or optional fields describe one state and some combination is meaningless (`is_paid=false, paid_at=...`). (b) The same fact is stored twice with nothing named that keeps the two equal.
**Not a violation.** A status or kind typed as free text: that is S15. Independent flags whose every combination makes sense. An open set of labels chosen by users. Loose types at the edge (requests, database rows) that are turned into strict types on entry. Two linked fields that only one operation can set together. Two facts that only start out equal and may later differ, such as where goods were booked from and where the present route starts. A stored copy that the design names as a cache or a snapshot in time.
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
**Violation.** (a) The service keeps changing business state between calls. (b) Its operation uses the data of only one object (then report O21 or O22 instead). (c) Its operations have generic names such as `process`, `handle` or `update_item`. (d) It returns transport or screen types.
**Not a violation.** Fields for injected collaborators or fixed settings. A plain function instead of a class: Percival and Gregory do exactly this. The suffix `Manager` alone, which ABP recommends.
**Fix.** Move Function to the owner, or Extract Function for the cross-object rule; rename after the activity.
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
**Not a violation.** Checks on the request itself (missing field, wrong format), a check that a thing the request names exists or was not already created, permission checks, transactions, retries, order of steps, mapping. A small area with no domain layer by stated choice.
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
**Source.** Microsoft, [Design a DDD-oriented microservice](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice.md), citing E. Evans; Percival and Gregory, [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc) and [validation appendix](https://raw.githubusercontent.com/cosmicpython/book/master/appendix_validation.asciidoc).

### A11 Ubiquitous Language within a Bounded Context
**Rule.** Inside one context, use one term for one concept and one model object for that term. Where the same word means different things to different users, split the model into contexts.
**Violation.** (a) Two names are used for the same concept inside one context (`Customer` and `Client`). (b) One object carries groups of fields that only different users need, and each operation uses only its own group (a `Product` with catalogue, stock and tax fields). (c) A central domain object bears a technical name that appears nowhere in the stated requirements.
**Not a violation.** The same word in two named contexts, each with its own object. The same identifier shared across contexts. Technical names for technical objects such as adapters. An established term of the field next to an everyday word for it, when only one of them names a type. Wording or spelling of names in general, which belongs to the clean-code rules. Different names in the in-memory model and in the database schema, if a mapping joins them in one place.
**Fix.** Rename to the domain term; split into Bounded Contexts and translate between them.
**Example.**
```
# bad:  Product(sku, photo, price, shelf, stock, tax_class)
# good: catalogue.Product(sku, photo, price)   stock.Product(sku, batches)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); Microsoft, [Identify domain-model boundaries](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/architect-microservice-container-applications/identify-microservice-domain-model-boundaries.md); M. Fowler, [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html).

## 2. Direction of links

### A12 The Dependency Rule
**Rule.** Links between layers point only inward, toward the business rules. The core names no user interface, database, framework or network type.
**Violation.** A core object has a field, parameter, return type, base class, annotation or import that belongs to an outer layer or an infrastructure library: a database session, an object-relational base class, an HTTP request, a file path that says where data is stored. Domain types that save themselves (Active Record) count. Quote the name and its layer.
**Not a violation.** Links from outer layers inward. Standard library types and small general-purpose libraries. An outer layer that skips a layer on its way inward, unless that misses a rule or the design forbids it (O7). A run-time call outward through an interface the core owns (A13). A small create-read-update-delete application that chose Active Record on purpose. A design that openly chooses plain presentation, domain and data layers, for the link from domain to data only.
**Fix.** Dependency inversion with a port and adapter; move the mapping to the storage layer. Guard it with an import-linter `layers` contract or ArchUnit `onionArchitecture()`.
**Example.**
```
# bad:  domain/order.py:  from sqlalchemy.orm import DeclarativeBase
# good: domain/order.py:  class Order: ...
#       storage/order_table.py: maps Order to a table
```
**Applies to.** `both`
**Severity.** `high`
**Source.** ArchUnit, [User guide, Onion Architecture](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc); import-linter 2.18, [layers contract](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz); Microsoft, [Architectural principles, Persistence ignorance](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); R. C. Martin, [excerpt of Clean Architecture](https://www.informit.com/articles/article.aspx?p=2832399) (search extract). M. Fowler, [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html).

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
**Source.** Percival and Gregory, [ch. 2](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_02_repository.asciidoc); Microsoft, [Architectural principles](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md) and [Infrastructure persistence layer](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design.md); ABP, [Repository best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/repositories.md); J. M. Garrido de Paz, [Hexagonal architecture](https://jmgarridopaz.github.io/content/hexagonalarchitecture) (search extract). M. Fowler, [Reducing Coupling](https://martinfowler.com/ieeeSoftware/coupling.pdf).

### A14 Simple data across boundaries
**Rule.** Pass plain data shaped for the receiver across a layer or context boundary. Do not pass live domain entities out, or framework and storage structures in.
**Violation.** A web, command-line or public interface operation accepts or returns an entity itself. A core operation accepts a request object, a database row, or parsed JSON as an untyped dictionary. A use case takes a domain entity as a parameter, so that each outside caller must load or build one first.
**Not a violation.** Returning an identifier or an immutable value object. Passing entities between the application layer and the domain, or between a repository and the domain. A one-layer tool where an extra copy of each type would add nothing. A command or event object as the input of a use case, if it holds only plain values.
**Fix.** Introduce a data transfer object or view model, with an explicit mapping at the edge.
**Example.**
```
# bad:  GET /members/7  -> Member           # entity, with all its fields
# good: GET /members/7  -> MemberView(id, display_name)
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Design a DDD-oriented microservice](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice.md); ABP, [Application service best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/application-services.md); R. C. Martin, [excerpt of Clean Architecture](https://www.informit.com/articles/article.aspx?p=2832399) (search extract). Percival and Gregory, [ch. 5](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_05_high_gear_low_gear.asciidoc) and [ch. 9](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_09_all_messagebus.asciidoc).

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
**Severity.** `high`; `medium` for two modules of the same layer that name only each other
**Source.** ArchUnit, [User guide, Slices](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc); import-linter 2.18, [acyclic siblings contract](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz); [Acyclic dependencies principle](https://en.wikipedia.org/wiki/Acyclic_dependencies_principle) (search extract); SonarSource, [rule S7091](https://rules.sonarsource.com/java/RSPEC-7091) (search extract). M. Fowler, [Reducing Coupling](https://martinfowler.com/ieeeSoftware/coupling.pdf).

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
**Source.** Doctrine, [Best practices](https://www.doctrine-project.org/projects/doctrine-orm/en/3.8/reference/best-practices.html) (search extract); reader notes of [E. Evans, Domain-Driven Design, ch. 5](https://www.goodreads.com/notes/18994167-domain-driven-design/26397184-richard-faust/202e1468-56e1-4449-b459-23583aff6eba) (search extract). Percival and Gregory, [epilogue](https://raw.githubusercontent.com/cosmicpython/book/master/epilogue_1_how_to_get_there_from_here.asciidoc), on two-way links as a hint of wrong aggregates.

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
**Source.** dependency-cruiser, [`moreUnstable`](https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/doc/rules-reference.md), citing R. C. Martin; [Empirical Software Engineering paper on the evolution of architecture smells](https://link.springer.com/content/pdf/10.1007/s10664-022-10132-7.pdf) for Arcan's 30% (search extract). *97 Things Every Programmer Should Know*, [The Road to Performance Is Littered with Dirty Code Bombs](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_74/README.md), which uses the same measure as a rule of thumb.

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
**Fix.** Hide Delegate, or move the behaviour to the object next to the data (O22).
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
**Source.** Microsoft, [Architectural principles, Explicit dependencies](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); Packt, Architecting ASP.NET Core Applications, [Service Locator](https://packtpub.com/en-kr/product/architecting-aspnet-core-applications-9781805123385/chapter/dependency-injection-10/section/understanding-the-service-locator-pattern-ch10lvl1sec72) (search extract). Percival and Gregory, [ch. 13](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_13_dependency_injection.asciidoc). R. Nystrom, Game Programming Patterns, [Service Locator](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/service-locator.markdown).

### A23 Use a module through its published interface
**Rule.** Each module states what others may use. Others link only to that.
**Violation.** Code outside a module names one of its private or undeclared parts, such as `stock._ledger`. In a design: a module has several objects, outside links go to its inner ones, and nothing says which are public.
**Not a violation.** Tests of the module's own parts. Links inside the module. Going around a level: that is O7. A one-file module whose names are all public.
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
**Source.** Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); Microsoft, [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md). M. Fowler, [DDD Aggregate](https://martinfowler.com/bliki/DDD_Aggregate.html).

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
**Violation.** A use case changes two or more aggregates in one step, and the document neither calls that a deliberate choice nor says what happens if the second change fails. An event is named as an order (`SendEmail`), can be changed, or is written by its receiver. An event handled later, from a queue, makes its receiver read back a value that may have changed since. Two receivers of one event work only in a certain order, and nothing states it.
**Not a violation.** Reading several aggregates and changing one. Creating several unrelated aggregates in a set-up or import task. Two aggregates in one transaction by a stated decision: Microsoft calls the question controversial and accepts this choice. A single-user tool where events would add nothing: one plain ordered call with a stated failure outcome is enough. A command, that is, a message with an imperative name, one handler, and a failure that returns to its sender. An event handled at once that carries only an identifier.
**Fix.** Raise a domain event and handle it separately, or redraw the aggregate if the rule really spans both.
**Example.**
```
# bad:  place_order(): order.place(); stock.reduce(); points.add()
# good: place_order(): order.place()  -> OrderPlaced
#       on OrderPlaced: stock.reduce()   on OrderPlaced: points.add()
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Domain events](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation.md); Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc) and [ch. 8](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_08_events_and_message_bus.asciidoc); [InfoQ summary of Vernon's rules](https://www.infoq.com/news/2014/12/aggregates-ddd) (search extract). Percival and Gregory, [ch. 10](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_10_commands.asciidoc); R. Nystrom, Game Programming Patterns, [Event Queue](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/event-queue.markdown) and [Observer](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/observer.markdown).

### A28 One Repository per aggregate root
**Rule.** Where repositories are used, give one to each aggregate root and none to anything else. It takes and returns whole aggregates.
**Violation.** A repository for a child entity or for each table (`OrderLineRepository`). A repository that decides business questions. A repository interface that hands out an open database query to its callers. Two repositories that write the same aggregate. A repository that has become a report service: methods that return totals, rankings or joined rows for a screen. A repository method that commits by itself, while a use case calls more than one (rate it low).
**Not a violation.** No repository at all: Microsoft calls the pattern optional. Separate read-only query objects. A generic base class behind specific repositories. Named finders that return whole aggregates, such as `overdue_loans(today)`, or the root that holds a given child.
**Fix.** Merge the child's repository into the root's; move the rule to the domain; replace the open query with named finders.
**Example.**
```
# bad:  OrderRepository, OrderLineRepository, OrderAddressRepository
# good: OrderRepository.get(order_id) -> Order   # with lines and address
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Infrastructure persistence layer](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design.md); Percival and Gregory, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); ABP, [Repository best practices](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/repositories.md). Percival and Gregory, [ch. 2](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_02_repository.asciidoc), [ch. 9](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_09_all_messagebus.asciidoc) and [ch. 12](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_12_cqrs.asciidoc).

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
**Source.** Microsoft, [Architectural principles, Bounded contexts](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md) and [Identify domain-model boundaries](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/architect-microservice-container-applications/identify-microservice-domain-model-boundaries.md); The Open Group, [Strategic patterns](https://pubs.opengroup.org/architecture/o-aa-standard/DDD-strategic-patterns.html) (search extract). Percival and Gregory, [ch. 11](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_11_external_events.asciidoc).

### A36 Concurrent change of one aggregate
**Rule.** Where several users or processes can change the same aggregate at once, say what stops one from overwriting the other or breaking a rule between them.
**Violation.** Three things together. (1) The operation loads an object, checks a limit or invariant on it, and saves it. (2) The document or code shows that two such operations can run at the same time: a web service, several workers, several users. (3) Nothing protects the save: no version number, lock, isolation level, unique constraint or single queue.
**Not a violation.** A single-user or single-process tool. Data that is only added, never checked against a limit. A stated decision that the last write wins. Protection that the storage library gives by default, if the project turns it on or names it.
**Fix.** Put a version number on the aggregate root and refuse a save on an old version, or lock the row; then say what happens on refusal (retry, or tell the user).
**Example.**
```
# bad:  course = courses.get(id); course.enrol(student); courses.save(course)
#       # two requests both see the last free seat
# good: courses.save(course, expected_version=course.version)   # else StaleCourse: retry
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Percival and Gregory, Architecture Patterns with Python, [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc) (version numbers, locks and isolation level as alternatives, with their costs).

### A37 A message handled twice
**Rule.** A handler of messages that can be delivered or tried again must leave the same state after the second time as after the first.
**Violation.** The design or code retries a handler, or takes messages from a queue, broker or webhook that may repeat them, and the handler adds, charges, sends or creates with no check that this message was already handled.
**Not a violation.** A handler that sets a value outright, so that repeating it changes nothing. A step whose repetition is stated to be harmless, such as a second log line. Events passed once inside one process, with no retry. A retry that runs only after a full rollback, with no effect outside the transaction.
**Fix.** Use the message's or the object's identifier: skip if already handled, or set the value and do not add to it.
**Example.**
```
# bad:  on PaymentReceived(m): account.balance += m.amount
# good: on PaymentReceived(m): account.record_payment(m.payment_id, m.amount)  # ignores a known id
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Percival and Gregory, Architecture Patterns with Python, [epilogue](https://raw.githubusercontent.com/cosmicpython/book/master/epilogue_1_how_to_get_there_from_here.asciidoc) (handlers should be idempotent so that retries are safe) and [validation appendix](https://raw.githubusercontent.com/cosmicpython/book/master/appendix_validation.asciidoc) (skip a message whose object already exists).

## 5. One home for each decision

### A30 Information Hiding
**Rule.** Give each design decision that may change, and each business rule, one home. Other modules must not need to know it.
**Violation.** Each of two or more modules must know how one decision is carried out, so one change means editing both: a rule that every adapter must word or apply for itself, a format that several modules read and write. Or the modules follow the steps of the process (`read`, `parse`, `write`) and two of them share knowledge of one format; Ousterhout calls this temporal decomposition. Name the decision and both places.
**Not a violation.** In code, the same limit, list, path or formula simply written out twice: that is S6. Equal values that mean different things. Knowing another module's public interface. Steps of a pipeline that each hide their own decision and pass a declared type. A summary in a document that points to the one home. An interface that shows how one part is built: that is O2.
**Fix.** Move the decision to one module and let others ask it; merge modules split by order of execution.
**Example.**
```
# bad:  Reader knows the CSV columns; Writer knows the CSV columns
# good: OrderFile.load(), OrderFile.save()      # columns known here only
```
**Applies to.** `both`
**Severity.** `high`
**Source.** Microsoft, [Architectural principles, DRY and encapsulation](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); D. Parnas, [On the Criteria To Be Used in Decomposing Systems into Modules](https://cse.sc.edu/~mgv/csce330f24/ParnasCriteria.pdf) (search extract); J. Ousterhout, [CS 190 Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign).

### A34 Open-Closed Principle (one home for the list of variants)
**Rule.** Where the document says variants exist or will be added, a new variant should mean adding a part, not editing several. The full list of variants is known in at most one place (Meyer's Single Choice).
**Violation.** The document names two or more current variants, or an announced one, and the choice between them appears in two or more objects. Or a central rule object must be edited for each new variant that the document promises.
**Not a violation.** One branch in one place: that one place is what Single Choice allows. A closed set that will not grow. Variation that nobody has asked for (O29). Exhaustive matching over a closed type in a functional style, where the compiler lists the places to edit.
**Fix.** Replace Conditional with Polymorphism, Strategy, or a registry in one module.
**Example.**
```
# bad:  Invoice, Email and Report each contain: if carrier == "post": ...
# good: Carrier.price(parcel), Carrier.label(parcel); one table of carriers
```
**Applies to.** `both`
**Severity.** `medium`
**Source.** Microsoft, [Domain events, on Open/Closed](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation.md); [Single Choice Principle](https://c2wiki.gothdyke.mom/SingleChoicePrinciple.html), copy of the community wiki (search extract).

## Where the sources disagree

- **Law of Demeter.** Lieberherr's page points to a study that links violations to defects, and says the form that matters cannot be decided by reading code. PMD warns that its own check gives many false reports. Side taken: keep the rule, severity low, and require the crossed borders to be named (A20).
- **What "single responsibility" means.** Martin moved from "one reason to change" to "one actor". Dan North calls the principle pointlessly vague. Side taken: one reason to change, tested by asking who would request each change, and only with two quoted operations (A4).
- **Repositories.** Percival and Gregory and ABP build on them. Microsoft calls them optional and prints Jimmy Bogard's objection that they hide useful storage features. ABP also bans generic repository interfaces in application code, while Microsoft shows a generic base. Side taken: optional, but one per root when used (A28).
- **What a finder may return.** Percival and Gregory accept a finder while it returns a single aggregate. Side taken: a list of whole roots is accepted too, which goes further than the book (A28).
- **One aggregate per transaction.** Vernon's rule is firm. Microsoft presents both one transaction and eventual consistency as valid choices. Side taken: report only an undeclared double change (A27).
- **Where ports live.** Microsoft and ABP put repository interfaces in the domain layer. Percival and Gregory often keep port and adapter in one file. Side taken: what counts is that the core does not import the technology (A13).
- **May the domain depend on storage?** In Fowler's plain three layers it does, and turning that link round is a common variation. Onion, hexagonal and clean architecture forbid it. Side taken: the inward form; where a design openly chooses plain layers, report only business rules mixed with storage detail (A12, A13).
- **Cycles.** The tools and the principle accept none. Fowler tolerates a local cycle, above all between two packages of one layer. Side taken: report every cycle, and rate a local pair lower (A15).
- **Service Locator.** Nystrom accepts one, sparingly, for a service that is single by nature, such as sound or display, but still advises passing the object first. Side taken: pass it (A22).
- **Folders by layer or by feature.** Simon Brown and many blog authors prefer feature or component; others layer first. Fowler accepts layers at the top of a small system and domain areas, layered inside, at the top of a larger one. No rule is given, because either can satisfy the link rules.
- **Limits.** Published coupling limits differ: 20 in PMD, Checkstyle and DesigniteJava, 95 for a type in Microsoft's CA1506. No agreed number exists for a god component. The numbers marked as this file's own or working limit are meant for small designs and have no published authority.

## Sources

### Opened (whole page, or the part used)
- Microsoft, .NET architecture guides, source text: [Design a DDD-oriented microservice](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice.md); [Design a microservice domain model](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model.md); [Implement value objects](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/implement-value-objects.md); [Infrastructure persistence layer](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design.md); [Domain events](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation.md); [Common web application architectures](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/common-web-application-architectures.md); [Architectural principles](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/modern-web-apps-azure/architectural-principles.md); [Identify domain-model boundaries](https://raw.githubusercontent.com/dotnet/docs/main/docs/architecture/microservices/architect-microservice-container-applications/identify-microservice-domain-model-boundaries.md)
- H. Percival and B. Gregory, Architecture Patterns with Python, authors' repository: [introduction](https://raw.githubusercontent.com/cosmicpython/book/master/introduction.asciidoc); [ch. 1](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_01_domain_model.asciidoc); [ch. 2](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_02_repository.asciidoc); [ch. 4](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_04_service_layer.asciidoc); [ch. 5](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_05_high_gear_low_gear.asciidoc); [ch. 7](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_07_aggregate.asciidoc); [ch. 8](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_08_events_and_message_bus.asciidoc); [ch. 9](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_09_all_messagebus.asciidoc); [ch. 10](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_10_commands.asciidoc); [ch. 11](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_11_external_events.asciidoc); [ch. 12](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_12_cqrs.asciidoc); [ch. 13](https://raw.githubusercontent.com/cosmicpython/book/master/chapter_13_dependency_injection.asciidoc); [epilogue](https://raw.githubusercontent.com/cosmicpython/book/master/epilogue_1_how_to_get_there_from_here.asciidoc); [validation appendix](https://raw.githubusercontent.com/cosmicpython/book/master/appendix_validation.asciidoc)
- R. Nystrom, Game Programming Patterns, author's repository: [Event Queue](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/event-queue.markdown); [Observer](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/observer.markdown); [Service Locator](https://raw.githubusercontent.com/munificent/game-programming-patterns/master/book/service-locator.markdown)
- 97 Things Every Programmer Should Know, edited by K. Henney: R. C. Martin, [The Single Responsibility Principle](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_76/README.md); [The Road to Performance Is Littered with Dirty Code Bombs](https://raw.githubusercontent.com/97-things/97-things-every-programmer-should-know/master/en/thing_74/README.md)
- M. Fowler: [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html); [DDD Aggregate](https://martinfowler.com/bliki/DDD_Aggregate.html); [Value Object](https://martinfowler.com/bliki/ValueObject.html); [Reducing Coupling](https://martinfowler.com/ieeeSoftware/coupling.pdf); part of [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html). The names in the "Fix" lines follow the second edition of Refactoring, by his [list of changes](https://martinfowler.com/articles/refactoring-2nd-changes.html); Extract Interface and Change Bidirectional Association to Unidirectional are names from the first
- J. Ousterhout, [CS 190 lecture notes, Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign)
- ABP Framework best practices: [Entities](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/entities.md); [Repositories](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/repositories.md); [Domain services](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/domain-services.md); [Application services](https://raw.githubusercontent.com/abpframework/abp/dev/docs/en/framework/architecture/best-practices/application-services.md)
- ArchUnit, [User guide, The Library API](https://raw.githubusercontent.com/TNG/ArchUnit/main/docs/userguide/008_The_Library_API.adoc)
- import-linter 2.18, [source package with contract documentation](https://files.pythonhosted.org/packages/44/07/139ada057c093cb2edd4db303a1eae2bb987fbfa4d9350ae830f770746a3/import_linter-2.18.tar.gz) (`docs/contract_types/`: layers, independence, acyclic siblings, protected, forbidden, private modules)
- dependency-cruiser, [Rules reference](https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/doc/rules-reference.md)
- PMD 7.0.0, [Java rule set, `category/java/design.xml`](https://repo1.maven.org/maven2/net/sourceforge/pmd/pmd-java/7.0.0/pmd-java-7.0.0.jar); [CouplingBetweenObjects source](https://raw.githubusercontent.com/pmd/pmd/main/pmd-java/src/main/java/net/sourceforge/pmd/lang/java/rule/design/CouplingBetweenObjectsRule.java)
- Checkstyle, [ClassFanOutComplexityCheck source](https://raw.githubusercontent.com/checkstyle/checkstyle/master/src/main/java/com/puppycrawl/tools/checkstyle/checks/metrics/ClassFanOutComplexityCheck.java)
- DesigniteJava: [default thresholds](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/ThresholdsDTO.java); [ModularizationSmellDetector](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/src/Designite/smells/designSmells/ModularizationSmellDetector.java); [README](https://raw.githubusercontent.com/tushartushar/DesigniteJava/master/README.md)

### Read only as search extracts (site blocked)
- R. C. Martin: [Clean Architecture excerpt](https://www.informit.com/articles/article.aspx?p=2832399); [ch. 26, The Main Component](https://www.oreilly.com/library/view/clean-architecture-a/9780134494272/ch26.xhtml); [Solid Relevance](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html)
- D. North, [Why Every Element of SOLID is Wrong](https://speakerdeck.com/tastapod/why-every-element-of-solid-is-wrong)
- V. Vernon, Implementing Domain-Driven Design, [excerpt 3](https://www.informit.com/articles/article.aspx?p=2020371&seqNum=3) and [excerpt 4](https://www.informit.com/articles/article.aspx?p=2020371&seqNum=4); [InfoQ on aggregates](https://www.infoq.com/news/2014/12/aggregates-ddd)
- E. Evans, Domain-Driven Design ch. 5 through [reader notes](https://www.goodreads.com/notes/18994167-domain-driven-design/26397184-richard-faust/202e1468-56e1-4449-b459-23583aff6eba); Doctrine, [Best practices](https://www.doctrine-project.org/projects/doctrine-orm/en/3.8/reference/best-practices.html)
- D. Parnas, [On the Criteria](https://cse.sc.edu/~mgv/csce330f24/ParnasCriteria.pdf)
- K. Lieberherr, [Law of Demeter](https://www2.ccs.neu.edu/research/demeter/demeter-method/LawOfDemeter/general-formulation.html)
- A. Riel's heuristics through [Grinnell](https://rebelsky.cs.grinnell.edu/Courses/CS223/2004F/Handouts/riel-heuristics.html)
- Architecture smells: [smell evolution study](https://link.springer.com/content/pdf/10.1007/s10664-022-10132-7.pdf); [Arcelli Fontana et al. on Arcan](https://boa.unimib.it/bitstream/10281/155470/1/PID4705339.pdf); [Sharma, Does your architecture smell?](https://speakerdeck.com/tusharma/does-your-architecture-smell)
- M. Seemann, [Composition Root location](https://blog.ploeh.dk/2019/06/17/composition-root-location/)
- S. Brown, [Package by component](https://dzone.com/articles/package-component-and)
- J. M. Garrido de Paz, [Hexagonal architecture](https://jmgarridopaz.github.io/content/hexagonalarchitecture); The Open Group, [DDD strategic patterns](https://pubs.opengroup.org/architecture/o-aa-standard/DDD-strategic-patterns.html)
- L. Plant, [Make illegal states unrepresentable](https://spookylukey.github.io/proficient-pythonista/make_illegal_states_unrepresentable.html); H. Wayne, [Making illegal states unrepresentable](https://buttondown.com/hillelwayne/archive/making-illegal-states-unrepresentable/)
- [Acyclic dependencies principle](https://en.wikipedia.org/wiki/Acyclic_dependencies_principle); [Single Choice Principle](https://c2wiki.gothdyke.mom/SingleChoicePrinciple.html); [Packt on Service Locator](https://packtpub.com/en-kr/product/architecting-aspnet-core-applications-9781805123385/chapter/dependency-injection-10/section/understanding-the-service-locator-pattern-ch10lvl1sec72)
- SonarSource, [S7091](https://rules.sonarsource.com/java/RSPEC-7091); Microsoft, [CA1506](https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1506)

### Known but not opened
- R. C. Martin, [The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html) (2012 post); A. Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/); J. Palermo, [The Onion Architecture](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/); all blocked
- E. Evans, [DDD Reference](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf); V. Vernon, [Effective Aggregate Design, parts 1 to 3](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf); blocked
- Books: E. Evans, Domain-Driven Design; V. Vernon, Implementing Domain-Driven Design; M. Fowler, Patterns of Enterprise Application Architecture; F. Buschmann et al., Pattern-Oriented Software Architecture vol. 1; R. Wirfs-Brock and A. McKean, Object Design; A. Riel, Object-Oriented Design Heuristics; B. Meyer, Object-Oriented Software Construction; M. Richards and N. Ford, Fundamentals of Software Architecture; J. Lakos, Large-Scale C++ Software Design
- NDepend documentation
