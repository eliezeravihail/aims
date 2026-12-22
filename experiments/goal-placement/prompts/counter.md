**Finder** (sees the program and `RULES.md`, nothing about where it came from)

> List every place in this code that breaks a rule in `RULES.md`. For each: the file and line, the rule number, what is
> wrong, and the change that would remove it. If you cannot point at a line, leave it out. Finding nothing is a valid
> answer. Report one cause once, even if it shows in several places.

**Scope** (added to the finder's and the checker's request only for the planted pairs, where the codebase is large)

> `CHANGE.patch` is a change that was just made to this code. Consider only violations that this change introduced.

**Merger** (new session; sees both finders' claims, each with a number)

> These claims were written by two people about the same code. Group the claims that describe the same underlying cause.
> Every claim number appears in exactly one group; a claim with no match is a group of its own.

**Checker** (new session; sees the program, `RULES.md`, and one claim at a time)

> Someone claims the following violation. Read the code and decide: is it really there, does the rule really forbid it,
> and are none of the rule's own exceptions met? Answer `yes` or `no`, with the lines that decide it.
