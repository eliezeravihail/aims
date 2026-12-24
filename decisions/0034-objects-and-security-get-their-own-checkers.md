---
title: "objects and levels of abstraction, and security, get checkers of their own; each fault has one owner"
date: 2026-12-24
---

**Context.** After 0033 the owner asked who is responsible for encapsulation, the right use of objects and the levels of
abstraction, in the manner of *Code Complete*, and asked for a security checker. The owner also preferred rules taken from the books
themselves where a free copy exists.

**Decision.** Two more rules files and checkers: `rules-objects.md` and `rules-security.md`, five in all. The rules on how one object
is built and used moved out of the architecture, smells and clean-code files into the objects file, so that a fault has one owner;
retired numbers are not used again. All files were corrected against books and articles that are open to read, and each lists what
was opened. The security file starts with steps of its own (assets, who may do what, where outside text enters) and says which
rules still matter for a program that runs on one person's computer.

**Why.** In the trial (`experiments/rules-check/README.md`) both found serious faults that the first three had not reported.
The things pass stays: the objects checker, too, did not say that the rejected designs were built from the wrong objects.

**Limits.** *Code Complete* and several other books are not free to read; their rules came through published checklists, summaries and
extracts, as each file says. The split was tightened after the last run and not run again.

**Rejected.** *Rules on objects left in three files* — the same fault came back from two or three checkers.
*A security checker that reports every missing protection* — existing reviewers agree that a finding needs a path from someone who
gains by it; what cannot be shown is listed as a question.
