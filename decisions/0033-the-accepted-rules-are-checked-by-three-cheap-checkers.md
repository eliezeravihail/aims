---
title: "the accepted rules are written out with their sources, and checked by three cheap checkers"
date: 2026-12-24
---

**Context.** `design-principles.md` names most accepted rules in one line each, with no sign to look for and no exceptions.
The owner found that aims still lacked clear rules for how code should look, and asked for three agents (code smells, clean
architecture, clean code), each with rules collected from what is already accepted, not invented.

**Decision.** Three rules files, about a hundred rules, each rule with its name, what violates it, what does not, the fix
and the source. One checker per file, on a cheap model, and the Guide verifies every finding (`rules-check.md`). The things
pass stays first and separate.

**Why.** In a trial on four designs and one code base (`experiments/rules-check/README.md`) few findings were false. The
checkers did not tell rejected designs from an accepted one, so they cannot replace the things pass.

**Limits.** The books themselves were not opened: their rules came through guides, tools, debates and search extracts, as each
file says. Severities and some numeric limits are the collector's judgement, and are marked.

**Rejected.** *One checker with all the rules* — the owner asked for the split; it was not compared with one.
*An `agents/` directory* — one procedure file and three rules files do the same, with no copy to keep in step.
