"""Adds up readings of a design (measurement.md, "The object reading") and compares designs.

    python3 design_reading.py READING [READING ...]                 one table row per reading
    python3 design_reading.py A1 A2 --against B1 B2                 two designs, read twice each: which is better, and by which row

A reading is a text file of lines "kind name: verdict | evidence", and a level map (level_map.py).
"""
import argparse
import re
import sys
from pathlib import Path

import level_map

LINE = re.compile(r"^\s*(thing|object|need|link|word|step)\s+(.+?)\s*:\s*([a-z-]+)\s*(?:\|\s*(.*))?$")
VERDICTS = {
    "thing": {"ok": 0, "missing": 1},
    "object": {"thing": 0, "value": 0, "outside": 0, "no-thing": 1, "property": 1},
    "need": {"ok": 0, "missing": 1},
    "link": {"needed": 0, "needless": 1, "bypass": 1},
    "word": {"heard": 1},
    "step": {"ok": 0, "no-doer": 1, "late": 1, "bypass": 1, "pass-on": 1},
}
ROWS = {"things": "things with no object of their own", "objects": "objects that are no thing", "needs": "needs with no operation",
        "links": "links that break the levels", "words": "details heard above their level", "steps": "steps that go wrong"}


def read(path):
    """row -> (faults by name, how many were looked at), and what is wrong with the reading itself."""
    text = path.read_text(encoding="utf-8")
    judged, real, problems = {kind: {} for kind in VERDICTS}, {}, []
    for line in text.splitlines():
        if found := LINE.match(line):
            kind, name, verdict, _ = found.groups()
            if verdict in VERDICTS[kind]:
                judged[kind][key(name)] = VERDICTS[kind][verdict]
                if kind == "object" and verdict != "value":     # small values must not thin out the faults
                    real[key(name)] = VERDICTS[kind][verdict]
            else:
                problems.append(f"{kind} {name}: no such verdict as {verdict}")
    directed, faults = level_map.check(*level_map.read(text))
    if not directed:
        problems.append("no links could be read: write the level map in the form level_map.py reads")
    inside = [(a, b, way) for a, b, way, _ in directed if way != "outside"]
    broken = {}
    for a, b, way in inside:
        name = key(f"{a} → {b}")
        if way == "up":
            broken[name] = 1
        elif way in ("sideways", "skip"):
            if name in judged["link"]:
                broken[name] = judged["link"][name]
            elif way == "sideways":
                problems.append(f"link {a} → {b}: sideways, and not judged")
    rows = {"things": faulty(judged["thing"]), "objects": faulty(real), "needs": faulty(judged["need"]),
            "links": ([name for name, bad in broken.items() if bad], len(inside)),
            "words": (list(judged["word"]), len(real)), "steps": faulty(judged["step"])}
    return rows, problems + faults


def key(name):
    return re.sub(r"\s*(→|->)\s*", " → ", re.sub(r"[`*]|\s*\((\d+|outside|shared)\)", "", name)).strip()


def faulty(judged):
    return [name for name, bad in judged.items() if bad], len(judged)


def share(row):
    faults, total = row
    return len(faults) / total if total else 0.0


def compare(ours, theirs):
    """The rows in order; the first in which every reading of one design beats every reading of the other decides."""
    for row in ROWS:
        a, b = [share(r[row]) for r in ours], [share(r[row]) for r in theirs]
        if max(a) < min(b):
            return row, "first"
        if max(b) < min(a):
            return row, "second"
    return None, None


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("readings", nargs="+", type=Path)
    options.add_argument("--against", nargs="+", type=Path, default=[])
    given = options.parse_args()
    taken = {}
    print(f"{'':28}" + "".join(f"{row:>12}" for row in ROWS))
    for path in given.readings + given.against:
        taken[path], problems = read(path)
        print(f"{str(path)[-27:]:28}" + "".join(f"{f'{len(f)} of {n}':>12}" for f, n in taken[path].values()))
        for problem in problems:
            print(f"    check the reading: {problem}", file=sys.stderr)
    if given.against:
        row, better = compare([taken[p] for p in given.readings], [taken[p] for p in given.against])
        print(f"better: the {better} design, by {ROWS[row]}" if row else "no row separates them")


if __name__ == "__main__":
    main()
