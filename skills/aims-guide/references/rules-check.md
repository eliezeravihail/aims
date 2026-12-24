# The rules check: five checkers, one rules file each

The rules are the accepted ones, collected from the known books, guides and tools, each with its source, what counts as a
violation, and what does not:

| checker | rules file | runs on |
|---|---|---|
| objects and levels of abstraction: how each object is built and used, and whether each level speaks its own language | `references/rules-objects.md` (O) | designs and code |
| clean architecture: modules, the direction of links, boundaries | `references/rules-clean-architecture.md` (A) | designs and code |
| code smells: signs of decay that show across the code | `references/rules-code-smells.md` (S) | designs and code |
| security: permissions, secrets, outside text, what happens when a check fails | `references/rules-security.md` (X) | designs and code |
| clean code: functions, names, errors, comments, tests | `references/rules-clean-code.md` (C) | code only |

## For the Guide

1. **The things pass comes first** (`references/review.md`). These checkers do not notice that a design is built from the
   wrong objects: they find faults in the objects they are given. Few findings do not mean a good design, and a design with
   more detail gets more of them. Never compare designs by the number of findings.
2. Start each checker as its own subagent, in parallel, on a cheap model (Sonnet or similar). Give it the full path of this
   file, of one rules file and of the target, and for a design also the problem it answers. Give it no opinion of yours.
   A rules file may open with steps of its own (the security file does): the checker does those first.
3. Open every finding yourself, against the target and against the rule's "Not a violation". Drop what does not hold, lower
   a severity that is exaggerated, and merge findings that share a cause: one fault can still arrive from two files. What remains fills the assessment form in the ordinary way (`references/measurement.md`).
4. Where sources disagree, each rules file ends with the dispute and the side taken. The owner of a project can take the
   other side; then write that in the project's root records and pass it to the checker.

## The score of existing code

The same rules, read backwards: not how to build, but how the thing stands. For each file add up the verified findings of the code smells and clean
code checkers, high 3, medium 2, low 1. Report the total, the few files that carry most of it, and the rules broken most often; a number with no findings behind it is
worth nothing.

- **Compare like with like:** the same software before and after a change, or files of similar length. Longer files collect more points by
  being longer.
- It was tested on classes that professionals had rated: of 24 pairs of similar length it picked the harder one in 22. It says nothing about
  the objects and their relations; for those use the object reading (`references/measurement.md`), which has not been tested against outside
  judges.

## For the checker

You are given one rules file and one target: a design document (with the problem it answers) or a code base.
Report the places where the target breaks a rule in the file. Nothing else: no general opinion, no praise, no rules of your own.

1. Read the whole rules file, then the whole target. If the file opens with steps to take before the rules, take them and put
   the result at the top of the report.
2. Go through the rules one by one, in order. Skip those whose "Applies to" does not fit the target.
3. For each rule, look for what "Violation" describes. When you find it, read "Not a violation" and drop the finding if any
   exception fits. If you cannot quote the evidence, there is no finding.
4. Where a rule or the introduction says that another file's rule owns a fault, leave that fault alone: another checker has it.
   One cause is one finding: if several rules catch the same cause, report it under the one that fits best and name the others.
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
