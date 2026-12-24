---
title: "Does aims help? Step 0: can the measures tell good software from bad?"
date: 2026-12-24
status: run. No measure passed. The main run does not start with these measures.
---

# Outcome

Step 0 asked about the measures, not about aims. **None of the four passed the gates that [`DESIGN.md`](DESIGN.md) set before the run.** Cost: $39.64 at list price.
No session hit its spending limit, and none named the benchmark.

| program | understand | change | maintain | separate |
|---|---|---|---|---|
| circuit_eval, aims | 1.00 | 1.000 | 1.00 | 0.30 |
| the same program, measured again | 1.00 | 0.999 | 1.00 | 0.60 |
| the same program, tangled on purpose | 1.00 | 0.999 | 1.00 | 0.00 |
| circuit_eval, plain | 1.00 | 0.999 | 1.00 | 0.70 |
| mvvault, aims | 1.00 | 0.963 | 1.00 | 0.10 |
| mvvault, plain | 1.00 | 0.918 | 1.00 | 0.20 |

| measure | known answer | room | repeats |
|---|---|---|---|
| understand | fails | fails | holds |
| change | holds on paper only: the tangled program is 0.0007 lower, and so is the second measurement of the sound one | fails | holds |
| maintain | fails | fails | holds |
| separate | holds | holds | **fails**: 0.30, then 0.60 |

# Why

**Understand, change, maintain: the programs are small enough to be read whole.** They have 660 to 860 lines at the handover (376 when tangled), and 930 to 2500 after stage 5. The stranger was
the cheaper model, and still it did nearly everything right, in the tangled program as well. The cost shows no burden either; it was lower for the tangled program:

| circuit_eval, cost of the strangers | aims | again | plain | tangled |
|---|---|---|---|---|
| understand | $0.15 | $0.15 | $0.18 | $0.10 |
| three changes | $1.40 | $1.50 | $1.60 | $0.80 |
| six repairs | $0.65 | $0.57 | $0.59 | $0.31 |

So for a program of this size and an agent as its maintainer, we saw no price for tangled code within three more stages. This is one tangled program; it says nothing of people or of large software.

**Separate: the result depends on what one attacker thinks of.** The same ten sentences and the same program gave seven broken, then four. Two causes, from the judge's reasons:

- Many successful attacks only pass a value of the wrong type (the text `"0"` for a bit, a `2`, a `None`). That tests type checks at run time more than separation.
- In one program the attacker mostly tried objects of its own that imitate the program's, which the judge rejects. It did not come to the attacks that worked elsewhere.

Between aims and plain nothing follows: the gap in circuit_eval (0.30 against 0.70) is hardly larger than the gap between two measurements of one program.

# One real fault seen

In circuit_eval the aims program checks how many operands a call has, then keeps the list it was handed. Whoever holds that list can change it afterwards, and the circuit is
invalid without a check. Both attackers found it. The plain program copies into a tuple on the way in. One case, so no rule is changed for it; it is the kind of
fault that "separated and safe" is meant to find.

# Reported only

| | aims | plain |
|---|---|---|
| building, circuit_eval / mvvault | $6.12 / $6.45 | $3.21 / $3.30 |
| hidden tests passing at the handover | 1.00 / 0.97 | 1.00 / 0.90 |
| lines at the handover | 685 / 660 | 860 / 793 |
| score by the rules, lower is better | 20 / 14 | 22 / 15 |

The object readings cannot be used: the prompt let readers write a verdict that the tool does not know, and a level map that it cannot read in mvvault. The wording of the prompt is mended, but not tried.

# What follows

- **Understand, change and maintain are dropped** for programs of this size. More questions or more faults of the same kind would not help, as the tangled program loses nothing.
- **Separate can be repaired**, and is the only one of the four that saw the tangled program: several attackers per program, a thing counting as broken when any of them breaks it, and only values of
  the kinds that the program says it takes. It has to pass the same three gates on the programs that exist before it is used.
- The gate "known answer" now asks for a lead of five points, the lead that the verdict asks for. As it was, a difference of 0.0007 passed. No measure's overall outcome changes.
