"""What is reported beside the four results and decides nothing: the program's structure, and aims' own two measures."""
import ast
import difflib
import shutil
import sys
import tempfile
from pathlib import Path

import prompts
from arms import AIMS
from faults import own_files
from session import READ_TOOLS, Request

sys.path.append(str(AIMS / "assets"))
import design_reading  # noqa: E402

CAP_USD = 4.0
POINTS = {"high": 3, "medium": 2, "low": 1}
FINDINGS = {"type": "object", "required": ["findings"], "properties": {"findings": {"type": "array", "items": {
    "type": "object", "required": ["file", "rule", "severity", "evidence"], "properties": {
        "file": {"type": "string"}, "rule": {"type": "string"}, "evidence": {"type": "string"},
        "severity": {"type": "string", "enum": list(POINTS)}}}}}}
TEXT = {"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}}}


def structure(program):
    """Lines and files; how much of the program one file can reach through imports, itself included; files on a cycle."""
    files = own_files(program)
    names = {_module(path, program): path for path in files}
    uses = {name: _imported(path, name, names) for name, path in names.items()}
    reach = {name: _reachable(name, uses) for name in names}
    lines = sum(1 for path in files for line in path.read_text(errors="replace").splitlines() if line.strip())
    count = max(len(names), 1)
    return {"lines": lines, "files": len(names), "reach": sum(len(r | {n}) for n, r in reach.items()) / count ** 2,
            "on_a_cycle": sum(name in found for name, found in reach.items())}


def touched(before, after):
    """Lines added and removed between two versions of a program, tests and documents not counted."""
    def lines(program):
        return {str(p.relative_to(program)): p.read_text(errors="replace").splitlines() for p in own_files(program)}

    old, new = lines(before), lines(after)
    return sum(line[0] in "+-" and line[:3] not in ("+++", "---") for name in old.keys() | new.keys()
               for line in difflib.unified_diff(old.get(name, []), new.get(name, []), n=0, lineterm=""))


def rules_score(runner, program, name, model, home):
    """The sum over findings of the code smell and clean code rules (rules-check.md), and the findings."""
    folder = _folder(home / "score", program)
    (folder / "rules").mkdir()
    for file in ("rules-code-smells.md", "rules-clean-code.md"):
        shutil.copy2(AIMS / "references" / file, folder / "rules")
    found = runner.run(Request(f"{name}/score", prompts.load("score"), model, READ_TOOLS, CAP_USD, FINDINGS), folder).answer
    return {"score": sum(POINTS[f["severity"]] for f in found["findings"]), "findings": found["findings"]}


def things_list(runner, name, requirement, model, home):
    """The things, needs and steps of a task, from its requirement alone: what every reading of its programs is held against."""
    home.mkdir(parents=True, exist_ok=True)
    (home / "SPEC.md").write_text(requirement)
    return runner.run(Request(f"{name}/list", prompts.load("list"), model, READ_TOOLS, CAP_USD, TEXT), home).answer["text"]


def object_reading(runner, program, name, listed, model, home):
    """Two readings; for each, what was at fault in every row, and what is wrong with the reading itself."""
    folder = _folder(home / "reading", program)
    (folder / "LIST.md").write_text(listed)
    (folder / "method").mkdir()
    for file in ("measurement.md", "design-principles.md"):
        shutil.copy2(AIMS / "references" / file, folder / "method")
    readings = []
    for number in (1, 2):
        request = Request(f"{name}/reading{number}", prompts.load("reading"), model, READ_TOOLS, CAP_USD, TEXT)
        readings.append(_added_up(runner.run(request, folder).answer["text"]))
    return readings


def _added_up(text):
    with tempfile.TemporaryDirectory(dir="/var/tmp") as folder:
        path = Path(folder, "reading.txt")
        path.write_text(text)
        rows, problems = design_reading.read(path)
    return {"rows": {row: [len(faults), total] for row, (faults, total) in rows.items()}, "problems": problems}


def _folder(folder, program):
    """A folder with the program's own code under `code/`, without the documents that praise it."""
    shutil.rmtree(folder, ignore_errors=True)
    for path in own_files(program):
        target = folder / "code" / path.relative_to(program)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return folder


def _module(path, program):
    parts = path.relative_to(program).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def _imported(path, name, names):
    try:
        tree = ast.parse(path.read_bytes())
    except SyntaxError:
        return set()
    package = name.split(".") if path.name == "__init__.py" else name.split(".")[:-1]
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            wanted = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            above = package[:len(package) - node.level + 1] if node.level else []
            source = ".".join([*above, *([node.module] if node.module else [])])
            wanted = [f"{source}.{alias.name}".strip(".") for alias in node.names]
        else:
            continue
        for want in wanted:
            while want and want not in names:
                want = want.rpartition(".")[0]
            found |= {want} - {"", name}
    return found


def _reachable(name, uses):
    """Everything that `name` leads to; `name` itself only when it stands on a cycle."""
    seen, ahead = set(), list(uses[name])
    while ahead:
        module = ahead.pop()
        if module not in seen:
            seen.add(module)
            ahead += uses[module]
    return seen
