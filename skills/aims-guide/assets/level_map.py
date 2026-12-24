"""Reads a level map (design-principles.md, section 0), checks it and, when asked, draws it.

    python3 level_map.py MAP                              check: counts, and every link that is not simply down
    python3 level_map.py MAP --picture levels.svg         the same, and a picture to show a person
    ... --labels "down,sideways,up,skip,outside"          the picture's legend in the reader's language

MAP is a text or Markdown file holding the map in the form the section shows: lines of levels ("1 the shop    Shop, Till",
one that starts with "outside", one with "shared"), then lines of links ("Shop (1) → Order (2)    orders: list[Order]").
"""
import argparse
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

LEVEL = re.compile(r"^\s*(\d+)\s+(\S.*?)(?:\s{2,}|\t)(\S.*)$")
UNNUMBERED = re.compile(r"^\s*(outside|shared)\s+(\S.*)$")
LINK = re.compile(r"^\s*(.+?)\s*\((\d+|outside|shared)\)\s*(?:→|->)\s*(.+?)\s*\((\d+|outside|shared)\)\s*(.*)$")
KINDS = {"down": "#7a8794", "sideways": "#d98200", "up": "#d1242f", "skip": "#8250df", "outside": "#9db4c9"}
QUIET = ("down", "outside")
BAND, GAP, BOX, CELL = 88, 62, 40, 150


def read(text):
    """The levels, top first, as (number, "outside" or "shared", name, objects); and the links as (from, to, stated levels, note)."""
    levels, links = [], []
    for line in text.splitlines():
        if link := LINK.match(line):
            start, stated_start, end, stated_end, note = link.groups()
            links.append((start, end, (stated_start, stated_end), note))
        elif level := LEVEL.match(line):
            number, name, objects = level.groups()
            levels.append((number, name, names(objects)))
        elif unnumbered := UNNUMBERED.match(line):
            levels.append((unnumbered[1], unnumbered[1], names(unnumbered[2])))
    return sorted(levels, key=rank), links


def names(text):
    return [name.strip() for name in text.split(",") if name.strip()]


def rank(level):
    return int(level[0]) if level[0].isdigit() else float("inf")


def direction(start, end):
    """From the two places and nothing else."""
    if "outside" in (start, end):
        return "outside"
    if start == "shared":
        return "up"
    steps = int(end) - int(start)
    return "up" if steps < 0 else "sideways" if steps == 0 else "down" if steps == 1 else "skip"


def check(levels, links):
    """The links with their directions, and what is wrong with the map itself."""
    home, faults, directed = {}, [], []
    for number, _, objects in levels:
        for name in objects:
            if name in home:
                faults.append(f"{name} stands on two levels: {home[name]} and {number}")
            home.setdefault(name, number)
    for start, end, stated, note in links:
        missing = [name for name in (start, end) if name not in home]
        if missing:
            faults.append(f"{start} → {end}: no level holds {', '.join(missing)}")
            continue
        if stated != (home[start], home[end]):
            faults.append(f"{start} → {end}: the link gives levels {stated[0]} and {stated[1]}, "
                          f"the list gives {home[start]} and {home[end]}")
        if home[end] != "shared":
            directed.append((start, end, direction(home[start], home[end]), note))
    linked = {name for start, end, *_ in links for name in (start, end)}
    faults += [f"{name} has no link" for name in home if name not in linked and home[name] != "shared"]
    return directed, faults


def picture(levels, links, labels):
    levels = [level for level in levels if level[0] != "shared"]
    drawn = {name for *_, objects in levels for name in objects}
    links = [link for link in links if link[0] in drawn]
    width = max(760, 40 + CELL * max(len(objects) for *_, objects in levels))
    spots = {}
    for row, (_, _, objects) in enumerate(levels):
        cell = (width - 40) / len(objects)
        for i, name in enumerate(objects):
            spots.setdefault(name, (row, 20 + cell * (i + .5), 64 + row * (BAND + GAP), min(cell - 10, 170)))
    height = 88 + len(levels) * (BAND + GAP) - GAP
    right_to_left = any("\u0590" <= c <= "\u08ff" for _, name, objects in levels for c in name + "".join(objects))
    edge, step = (width - 20, -145) if right_to_left else (20, 145)
    out = [f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="14" '
           f'fill="#1f2933" direction="{"rtl" if right_to_left else "ltr"}"><rect width="{width}" height="{height}" fill="#fff"/><defs>']
    out += [f'<marker id="{kind}" viewBox="0 0 8 8" refX="1" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto">'
            f'<path d="M0 0L8 4L0 8z" fill="{colour}"/></marker>' for kind, colour in KINDS.items()]
    out.append("</defs>")
    for row, (number, name, _) in enumerate(levels):
        y, outside = 30 + row * (BAND + GAP), number == "outside"
        title = name if outside else f"{number}. {name}"
        out.append(f'<rect x="6" y="{y}" width="{width - 12}" height="{BAND}" rx="10" fill="{"#f6f6f6" if outside else "#eef3f8"}"/>'
                   f'<text x="{edge}" y="{y + 21}" font-weight="700">{escape(labels["outside"] if title == "outside" else title)}</text>')
    for start, end, kind, _ in sorted(links, key=lambda link: link[2] not in QUIET):
        dashes = ' stroke-dasharray="4 4"' if kind == "outside" else ""
        out.append(f'<path d="{curve(spots[start], spots[end])}" fill="none" stroke="{KINDS[kind]}" '
                   f'stroke-width="{1.5 if kind in QUIET else 2.4}" marker-end="url(#{kind})"{dashes}/>')
    for name, (_, x, y, box) in spots.items():
        fit = f' textLength="{box - 10:.0f}" lengthAdjust="spacingAndGlyphs"' if len(name) * 8 > box - 10 else ""
        out.append(f'<rect x="{x - box / 2}" y="{y}" width="{box}" height="{BOX}" rx="6" fill="#fff" stroke="#52606d"/>'
                   f'<text x="{x}" y="{y + 25}" text-anchor="middle"{fit}>{escape(name)}</text>')
    counts = Counter(kind for _, _, kind, _ in links)
    out += [f'<text x="{edge + step * i}" y="{height - 16}" font-weight="700" fill="{KINDS[kind]}">{escape(labels[kind])} ({counts[kind]})</text>'
            for i, kind in enumerate(KINDS)]
    return "\n".join(out + ["</svg>"])


def curve(start, end):
    (row, x, y, _), (end_row, end_x, end_y, _) = start, end
    if row == end_row:
        dip = y + BOX + 28 + abs(x - end_x) * .07
        return f"M{x} {y + BOX} C{x} {dip},{end_x} {dip},{end_x} {end_y + BOX + 7}"
    return f"M{x} {y + BOX} L{end_x} {end_y - 7}" if end_row > row else f"M{x} {y} L{end_x} {end_y + BOX + 7}"


def main():
    options = argparse.ArgumentParser(description="Check a level map, and draw it when asked.")
    options.add_argument("map", type=Path)
    options.add_argument("--picture", type=Path, metavar="FILE.svg")
    options.add_argument("--labels", default=",".join(KINDS))
    given = options.parse_args()
    labels = names(given.labels)
    if len(labels) != len(KINDS):
        options.error(f"--labels needs {len(KINDS)} words: {','.join(KINDS)}")
    levels, links = read(given.map.read_text(encoding="utf-8"))
    if not levels or not links:
        sys.exit("No level map found: it needs lines of levels and lines of links.")
    directed, faults = check(levels, links)
    counts = Counter(kind for _, _, kind, _ in directed)
    print(", ".join(f"{kind} {counts[kind]}" for kind in KINDS))
    for start, end, kind, note in directed:
        if kind not in QUIET:
            print(f"  {kind}: {start} → {end}   {note}")
    for fault in faults:
        print(f"  map: {fault}")
    if given.picture:
        given.picture.write_text(picture(levels, directed, dict(zip(KINDS, labels))), encoding="utf-8")


if __name__ == "__main__":
    main()
