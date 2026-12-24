# The rules check: three checkers, one rules file each

The rules are the accepted ones, collected from the known books, guides and tools, each with its source, what counts as a
violation, and what does not:

| checker | rules file | runs on |
|---|---|---|
| code smells | `references/rules-code-smells.md` (S) | designs and code |
| clean architecture | `references/rules-clean-architecture.md` (A) | designs and code |
| clean code: functions, names, errors, comments | `references/rules-clean-code.md` (C) | code only |

## For the Guide

1. **The things pass comes first** (`references/review.md`). These checkers do not notice that a design is built from the
   wrong objects: they find faults in the objects they are given. Few findings do not mean a good design, and a design with
   more detail gets more of them. Never compare designs by the number of findings.
2. Start each checker as its own subagent, in parallel, on a cheap model (Sonnet or similar). Give it the full path of this
   file, of one rules file and of the target, and for a design also the problem it answers. Give it no opinion of yours.
3. Open every finding yourself, against the target and against the rule's "Not a violation". Drop what does not hold, lower
   a severity that is exaggerated, and merge findings that share a cause: the three files overlap, so one fault can arrive
   from two of them. What remains fills the assessment form in the ordinary way (`references/measurement.md`).
4. Where sources disagree, each rules file ends with the dispute and the side taken. The owner of a project can take the
   other side; then write that in the project's root records and pass it to the checker.

## For the checker

You are given one rules file and one target: a design document (with the problem it answers) or a code base.
Report the places where the target breaks a rule in the file. Nothing else: no general opinion, no praise, no rules of your own.

1. Read the whole rules file, then the whole target.
2. Go through the rules one by one, in order. Skip those whose "Applies to" does not fit the target.
3. For each rule, look for what "Violation" describes. When you find it, read "Not a violation" and drop the finding if any
   exception fits. If you cannot quote the evidence, there is no finding.
4. One cause is one finding: if several rules catch the same cause, report it under the one that fits best and name the others.
   If one cause shows in many places, report it once and list the places.
5. Before writing, reread each finding as its author would, with the target open, and delete it if the author could answer
   with something that is already on the page. A finding that would make the target worse if fixed is wrong.
6. Do not aim for a number. No findings is a proper result.

Write the report as:

## Findings
### <rule ID and name> · <high|medium|low> · <sure|likely>
**Where.** file or section, and line or name
**Evidence.** a short quotation
**Why.** one or two sentences, using the rule's words
**Fix.** one sentence, concrete for this target
(most severe first)

## Considered and dropped
One line for each serious candidate you dropped, and the exception that saved it.

## Checked
The IDs of all rules you checked, and those skipped with the reason.
