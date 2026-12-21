"""The decision rules of planted-flaws, as code. Frozen before any judge runs; stdlib only.

    python3 rules.py                  the odds of each verdict, for reviewers of known quality
    python3 rules.py results.jsonl    the verdicts

results.jsonl holds one JSON object per judge session:
    {"step": "1A", "case": "M1", "chose": "sound" | "flawed" | "none"}
    {"step": "1B" | "2" | "3", "instrument": "plain" | "aims", "case": "M1", "carrier": "K",   (carrier: step 3 only)
     "version": "sound" | "flawed", "named_target": true | false}
"""
import json
import sys
from collections import defaultdict
from math import ceil, comb

SESSIONS_1A = 6      # per pair: three with the sound version shown first, three with it second
SEEN = 5             # 1A: a pair is seen when at least this many sessions choose the sound version
SAMPLES = 3          # 1B, 2, 3: sessions per version, per instrument
UNITS = {"1A": 12, "1B": 12, "3": 12}               # step 3: 6 cases x 2 carriers
PASS = {"1A": 10, "1B": 9, "3": 9}                  # at least this many units
FAIL = {"1A": 7, "1B": 6, "3": 6}                   # at most this many units
STABLE, UNSTABLE = 18, 12                           # of the 24 (case, version) cells of 1B, unanimous


def discriminated(on_flawed, on_sound):
    """The target is named in a majority of sessions where it exists, and in at most one where it does not."""
    return on_flawed >= 2 and on_sound <= 1


def verdict(step, good, units):
    """Step 2 re-tests only the cases 1B discriminated, so its bars are shares of however many entered."""
    if step == "2":
        passes, fails = ceil(0.8 * units), units // 2
    else:
        passes, fails = PASS[step], FAIL[step]
    return "PASS" if good >= passes else "FAIL" if good <= fails else "PARTIAL"


def decide(rows):
    chose, named = defaultdict(list), defaultdict(lambda: {"flawed": [], "sound": []})
    for r in rows:
        if r["step"] == "1A":
            chose[r["case"]].append(r["chose"])
        else:
            named[r["step"], r["instrument"]][r["version"]].append((r["case"], r.get("carrier"), r["named_target"]))
    if chose:
        expect(len(chose) == UNITS["1A"], f"1A: {len(chose)} cases")
        for case, votes in chose.items():
            expect(len(votes) == SESSIONS_1A, f"1A {case}: {len(votes)} sessions")
        good = [c for c, v in sorted(chose.items()) if v.count("sound") >= SEEN]
        print(f"1A         {verdict('1A', len(good), len(chose))}  seen {len(good)}/{len(chose)}: {' '.join(good)}")
    for (step, instrument), versions in sorted(named.items()):
        cells = defaultdict(lambda: {"flawed": [], "sound": []})
        for version, sessions in versions.items():
            for case, carrier, hit in sessions:
                cells[case, carrier][version].append(hit)
        for unit, c in cells.items():
            expect(all(len(v) == SAMPLES for v in c.values()), f"{step} {instrument} {unit}: wrong session count")
        if step in UNITS:
            expect(len(cells) == UNITS[step], f"{step} {instrument}: {len(cells)} units")
        good = [u for u, c in cells.items() if discriminated(sum(c["flawed"]), sum(c["sound"]))]
        names = " ".join(sorted("/".join(filter(None, u)) for u in good))
        print(f"{step:<3}{instrument:<8}{verdict(step, len(good), len(cells))}  discriminated {len(good)}/{len(cells)}: {names}")
        if step == "1B":
            same = sum(len(set(v)) == 1 for c in cells.values() for v in c.values())
            word = "STABLE" if same >= STABLE else "UNSTABLE" if same <= UNSTABLE else "MIXED"
            print(f"   {instrument:<8}{word}  unanimous {same}/24 cells")


def expect(ok, message):
    if not ok:
        sys.exit(f"incomplete or malformed results — no verdict: {message}")


def between(n, p, low, high):
    return sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(low, high + 1))


def odds():
    print("1A: chance a session picks the sound version -> odds of each verdict")
    for p in (0.5, 0.7, 0.8, 0.9, 0.95):
        q = between(SESSIONS_1A, p, SEEN, SESSIONS_1A)
        print(f"  {p:.2f}              PASS {between(12, q, PASS['1A'], 12):6.1%}   FAIL {between(12, q, 0, FAIL['1A']):6.1%}")
    print("1B: chance the target is named when present / when absent -> odds of each verdict")
    for hit, false in ((0.5, 0.5), (0.3, 0.3), (0.6, 0.1), (0.7, 0.2), (0.8, 0.1), (0.85, 0.1), (0.9, 0.05)):
        q = between(SAMPLES, hit, 2, SAMPLES) * between(SAMPLES, false, 0, 1)
        print(f"  {hit:.2f} / {false:.2f}       PASS {between(12, q, PASS['1B'], 12):6.1%}   FAIL {between(12, q, 0, FAIL['1B']):6.1%}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            decide([json.loads(line) for line in f if line.strip()])
    else:
        odds()
