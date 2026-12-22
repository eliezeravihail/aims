# Clean-code rules

Each rule can be broken at a place someone can point to. A violation is a line, the rule it breaks, and the change
that would remove it.

1. **One rule, one place.** A check, a calculation or a fact about the domain is written once, and everyone uses that
   one. A second copy is a violation even when it is short and well named.
2. **A new thing is not disguised as an existing one.** Do not represent a concept as an empty, special or reserved
   value of a neighbouring one (a text label as "a link with no address").
3. **Private means private.** Never use another module's private member, unless there is no other way at all.
4. **Behaviour sits with its type.** Where each kind already has its own class, do not ask from outside "if it is
   kind A do this, if kind B do that". In a small separate piece with no such family, a plain branch is fine.
5. **Values that cross modules have names.** Pass `result.size`, not `result[1]`, and not a bare dictionary whose keys
   the reader must guess.
6. **No general layer for one use.** No base class, registry or factory with a single implementation, unless that is
   the uniform structure of the rest of the system.
7. **No dependency cycles.** Two modules never import each other, directly or through a third.
8. **No behaviour switches in a signature.** A boolean parameter that makes a function do one of two different jobs
   means there are two functions.
9. **Failures are not hidden.** Do not swallow an exception, and do not report a failure through a magic value.
10. **Rules are apart from input and output.** A function that decides something about the domain does not also read
    files, print or parse arguments.
11. **Shared state has one writer.** Module-level or shared mutable state is not changed from several places.
12. **Nothing dead, nothing false.** No unused or commented-out code, and no comment or name that contradicts the code.
