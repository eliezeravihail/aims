# Rules check: do three cheap checkers find real faults?

**Question.** Given a file of accepted rules, does a cheap model find real violations without many false alarms?

**Setup.** One run per cell, Sonnet, procedure as in `rules-check.md`. The targets are four designs and one Python code base of
about 2,600 lines. Two designs had been rejected by the owner because their objects were wrong; one had been accepted; one is the
known cargo-shipping example, as a sound control. The checkers were not told which was which. Clean code ran on the code only.

**Findings returned**

| target | architecture | smells | clean code |
|---|---|---|---|
| rejected design 1 | 3 | 3 | – |
| rejected design 2 | 3 | 2 | – |
| accepted design | 7 | 3 | – |
| cargo control | 5 | 1 | – |
| code base | 14 | 17 | 25 |

**Reading them against the targets** (by the same session that built the check, so not blind). Of 83, about 60 hold, counting
a fault once for each checker that reported it. About 18 are true but petty or a matter of taste, several with an exaggerated
severity. Four or five are wrong; three of those are from the architecture checker on the control.

- Reproduced by running the code: a failed version-control check returns "nothing unsaved", so the screen says that all is
  backed up.
- Confirmed by reading: a function that sends alerts is called only from the tests; a list of matters and the screen that shows
  it depend on a hidden common order; a secret key travels to the screen inside a returned object; in the control, a stored
  value goes stale because the operations that change its inputs do not receive what is needed to work it out again.

**What it does not do.** The accepted design got more findings than either rejected one, because it states more. No checker
said that the rejected designs were built from the wrong objects. The things pass is still needed, and the number of findings
is not a grade.

**Changed after the trial, not run again.** Reference data that never changes may be held as an object (A26); an established term
beside an everyday word (A11); a precondition visible in a short body (C28); section headings (C29); lower severity for a
missing optional declaration (C9).

**Limits.** One run per cell, one judge, one code base.
