# Rules check: do cheap checkers find real faults?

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

# Second round: objects and levels, security, and the corrected rules

Same targets, same procedure, one run per cell. The objects and security files were new; the other three had been corrected against
books that are open to read, and rules had moved between the files. "–" is a cell that was not run.

| target | objects | security | architecture | smells | clean code |
|---|---|---|---|---|---|
| rejected design 1 | 3 | 5 | – | – | – |
| rejected design 2 | 2 | – | – | – | – |
| accepted design | 3 | 4 | 6 | – | – |
| cargo control | 4 | 3 | 6 | – | – |
| code base | 13 | 6 | 12 | 25 | 27 |

Again read by the session that built the check. The security findings on the code and the main ones of the other checkers were
compared with the code; the rest were judged from the report. None was plainly false. Perhaps a quarter are petty.

- **New and serious.** In the code, a permission that opens by a side way, and a comparison of texts that fails when one was shortened
  on its way (reproduced alone, not in the whole program). In the accepted design, an approval is not tied to the
  exact act and can be used twice; text from one agent is typed into another's session with no border; a letter does not guard its
  own states. In the control, a stated need has no operation that serves it.
- **Still not found.** No checker said that the rejected designs were built from the wrong objects.
- **Still reported twice or three times.** A list written in two modules, states kept as text, a failure returned as a value. The rules
  that caught them now name one owner (S6, S15, C9 and others). This last change was not run.

# The level map: does it show violations that a design denies?

A cheap model wrote the level map of three of the designs from the text of `design-principles.md` §0, with no hint.

- **Accepted design.** It says "up: none" and "sideways: four". The map gave three links up and seven sideways, the known one
  (something handed in that stores the identifier of the session above it) among them, and in a second run four and five.
- **Rejected design 1.** Nothing up or sideways. Its map is tidy because it is made of layers of operations: the map does not
  replace the things pass.
- **Cargo control.** Ten up and 23 skips at first, mostly noise. Connections to the outside and shared plain words were then counted
  apart: four up, six skips. Three of the four pointed at a voyage, which had been placed beside the cargo. With the rule that an
  independent thing stands below those that refer to it, applied by hand to the same map, one remains.
- **Hiding a violation.** Moving the session below in the accepted design's map, by hand, raised the links up from four to five.

**Limits.** One or two runs per design. Placing differs between runs, and so do the counts: compare the named links, not the numbers.
Not tested: whether a designer who makes the map produces a cleaner design.
