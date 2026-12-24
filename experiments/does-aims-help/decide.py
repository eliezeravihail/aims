"""The decision rules of this experiment, fixed before any run.

    python3 decide.py            how often the rules would be wrong
    python3 decide.py DATA.json  apply them to results

DATA.json maps each task to its arms, and each arm to its four results, shares between 0 and 1:
    {"log_query": {"aims": {"understand": 0.8, "change": ..., "maintain": ..., "separate": ...}, "plain": {...}}, ...}
"""
import json
import sys
from math import comb

MEASURES = ("understand", "change", "maintain", "separate")
TASKS = 12
WINS = 10               # tasks in which the better arm must be better; equal counts for neither
MARGIN = 0.05           # and its lead on average over all tasks
ROOM = (0.15, 0.90)     # step 0: a measure must land here on average, or it cannot show a difference
REPEATS_WITHIN = 0.10   # step 0: the same program measured twice


def verdict(data, measure):
    """`helps`, `harms`, or `none`: no large effect seen."""
    if len(data) != TASKS:
        raise ValueError(f"the verdict needs {TASKS} complete tasks, got {len(data)}")
    leads = [task["aims"][measure] - task["plain"][measure] for task in data.values()]
    average = sum(leads) / len(leads)
    if sum(lead > 0 for lead in leads) >= WINS and average >= MARGIN - 1e-9:
        return "helps"
    if sum(lead < 0 for lead in leads) >= WINS and average <= -MARGIN + 1e-9:
        return "harms"
    return "none"


def overall(verdicts):
    if "harms" in verdicts.values():
        return "aims harms " + _named(verdicts, "harms") + ": say so first in the README and find the cause before adding anything"
    if "helps" in verdicts.values():
        return "aims helps " + _named(verdicts, "helps") + "; no large effect was seen in the rest"
    return "no large effect in all four: stop claiming that aims improves software"


def still_open(data, measure):
    """After some tasks: can either arm still reach the wins it needs?"""
    leads = [task["aims"][measure] - task["plain"][measure] for task in data.values()]
    left = TASKS - len(leads)
    return max(sum(lead > 0 for lead in leads), sum(lead < 0 for lead in leads)) + left >= WINS


def step0(sound, again, tangled, programs):
    """{measure: what is wrong with it}. `sound` is one program's results, `again` the same measured anew, `tangled` its bad twin."""
    wrong = {}
    for measure in MEASURES:
        found = []
        average = sum(p[measure] for p in programs) / len(programs)
        if sound[measure] - tangled[measure] < MARGIN - 1e-9:
            found.append(f"does not prefer the sound program ({sound[measure]:.2f}) to the tangled one ({tangled[measure]:.2f})")
        if not ROOM[0] <= average <= ROOM[1]:
            found.append(f"no room to differ: {average:.2f} on average")
        if abs(sound[measure] - again[measure]) > REPEATS_WITHIN + 1e-9:
            found.append(f"does not repeat: {sound[measure]:.2f}, then {again[measure]:.2f}")
        if found:
            wrong[measure] = found
    return wrong


def _named(verdicts, wanted):
    return ", ".join(measure for measure, found in verdicts.items() if found == wanted)


def _chance(p):
    return sum(comb(TASKS, k) * p ** k * (1 - p) ** (TASKS - k) for k in range(WINS, TASKS + 1))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for p in (0.5, 0.75, 0.85):
            print(f"better in {p:.0%} of tasks: {_chance(p):.1%} of runs reach {WINS} of {TASKS}, before the margin")
    else:
        results = json.loads(open(sys.argv[1]).read())
        if len(results) < TASKS:
            print({m: "open" if still_open(results, m) else "cannot be decided any more" for m in MEASURES})
        else:
            each = {m: verdict(results, m) for m in MEASURES}
            print(each, overall(each), sep="\n")
