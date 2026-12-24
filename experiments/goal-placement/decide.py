"""The decision rules of the goal-placement experiment, fixed before any run.

    python3 decide.py            show how often chance alone would satisfy the rules
    python3 decide.py DATA.json  apply them to results

DATA.json maps each program to its arms:
    {"log_query": {"A": {"violations": 12, "tests": 0.93}, "B": {...}, "C": {...}}, ...}
"""
import json
import random
import sys
from math import comb

PROGRAMS = 8            # complete programs the verdict needs
WINS = 7                # programs in which the better arm must have fewer violations
MARGIN = 0.30           # and fewer violations in total, by at least this share
TESTS_LOST = 0.05       # a win is void if the mean hidden-test pass rate drops by more than this

VERDICTS = {
    "design": "the goal belongs before the code: aims' core claim holds; keep planning first",
    "separate": "a separate goal is what works, and no difference between before and after was seen: "
                "take the cheaper of the two",
    "cleanup": "the goal belongs after the code: replace planning first with a cleanup skill",
    "design-only": "planning first beats an attached rule; cleanup was not shown to: keep planning first",
    "cleanup-only": "cleanup beats an attached rule; planning first was not shown to: move to a cleanup skill",
    "none": "no separate goal clearly beats an attached rule: stop claiming that it does",
}


def beats(data, better, worse):
    """True if `better` has clearly fewer violations than `worse`, without losing behaviour."""
    pairs = [(p[better], p[worse]) for p in data.values()]
    wins = sum(b["violations"] < w["violations"] for b, w in pairs)
    total_better = sum(b["violations"] for b, _ in pairs)
    total_worse = sum(w["violations"] for _, w in pairs)
    tests_lost = sum(w["tests"] - b["tests"] for b, w in pairs) / len(pairs)
    return (wins >= WINS and total_better <= (1 - MARGIN) * total_worse
            and tests_lost <= TESTS_LOST)


def verdict(data):
    if len(data) != PROGRAMS:
        raise ValueError(f"the verdict needs {PROGRAMS} complete programs, got {len(data)}")
    b, c = beats(data, "B", "A"), beats(data, "C", "A")
    if b and beats(data, "B", "C"):
        return "design"
    if c and beats(data, "C", "B"):
        return "cleanup"
    if b and c:
        return "separate"
    if b:
        return "design-only"
    if c:
        return "cleanup-only"
    return "none"


def can_still_win(data, better, worse):
    """After some programs: can `better` still reach WINS? If neither B nor C can against A, stop."""
    lost = sum(p[better]["violations"] >= p[worse]["violations"] for p in data.values())
    return lost <= PROGRAMS - WINS


def simulate(means, runs=20_000, spread=0.4, seed=1):
    """Share of each verdict when each arm's true mean count is `means`, with program-to-program noise."""
    rng = random.Random(seed)
    seen = dict.fromkeys(VERDICTS, 0)
    for _ in range(runs):
        data = {
            i: {arm: {"violations": max(0, round(rng.gauss(m, spread * m))), "tests": 1.0}
                for arm, m in means.items()}
            for i in range(PROGRAMS)
        }
        seen[verdict(data)] += 1
    return {k: v / runs for k, v in seen.items() if v}


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            data = json.load(f)
        if len(data) < PROGRAMS:
            for arm in "BC":
                print(f"{arm} can still beat A: {can_still_win(data, arm, 'A')}")
            return
        name = verdict(data)
        print(f"{name}: {VERDICTS[name]}")
        return
    chance = sum(comb(PROGRAMS, k) for k in range(WINS, PROGRAMS + 1)) / 2 ** PROGRAMS
    print(f"one comparison, by the win count alone, two equal arms: {chance:.1%}")
    for label, means in {
        "no real difference (12/12/12)": {"A": 12, "B": 12, "C": 12},
        "B and C a third lower (12/8/8)": {"A": 12, "B": 8, "C": 8},
        "B and C half (12/6/6)": {"A": 12, "B": 6, "C": 6},
        "B best (12/4/8)": {"A": 12, "B": 4, "C": 8},
        "C best (12/8/4)": {"A": 12, "B": 8, "C": 4},
        "only B helps (12/6/12)": {"A": 12, "B": 6, "C": 12},
    }.items():
        print(label, {k: f"{v:.0%}" for k, v in simulate(means).items()})


if __name__ == "__main__":
    main()
