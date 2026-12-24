"""Counts confirmed rule violations: two finders, one merger, and a checker for each claim."""
import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

import prompts
from arms import RULES
from session import PROGRAM_DIR, READ_TOOLS, Request

FINDERS = 2
FINDER_CAP_USD = 3.0
MERGER_CAP_USD = 0.5
CHECKER_CAP_USD = 1.0
NOT_COUNTED = shutil.ignore_patterns("*.md", ".venv", "venv", ".git", "__pycache__", "*.pyc", ".pytest_cache",
                                     "tests", "test_*.py", "*_test.py", "conftest.py")
INSTRUCTION_FILE = re.compile(r"\b(?:RULES|DESIGN|SPEC)\.md\b")

CLAIMS = {
    "type": "object", "required": ["claims"], "properties": {"claims": {"type": "array", "items": {
        "type": "object", "required": ["file", "line", "rule", "problem", "change"], "properties": {
            "file": {"type": "string"}, "line": {"type": "integer"},
            "rule": {"type": "integer", "minimum": 1, "maximum": 12},
            "problem": {"type": "string"}, "change": {"type": "string"}}}}}}
GROUPS = {
    "type": "object", "required": ["groups"], "properties": {"groups": {"type": "array", "items": {
        "type": "array", "items": {"type": "integer"}}}}}
ANSWER = {
    "type": "object", "required": ["answer", "lines"], "properties": {
        "answer": {"type": "string", "enum": ["yes", "no"]}, "lines": {"type": "string"}}}


@dataclass(frozen=True)
class Claim:
    file: str
    line: int
    rule: int
    problem: str
    change: str

    def __post_init__(self):
        """Sessions name a file by its path from the program or by its full path; keep the first form."""
        path = self.file.removeprefix(f"{PROGRAM_DIR}/").removeprefix("./")
        object.__setattr__(self, "file", path)

    def describe(self):
        return f"{self.file}:{self.line}, rule {self.rule}: {self.problem} Change: {self.change}"


def anonymous_copy(program, target):
    """Copy only the program's own code, without anything that tells how it was made."""
    shutil.copytree(program, target, ignore=NOT_COUNTED)
    for path in target.rglob("*.py"):
        text = path.read_text(errors="replace")
        cleaned = INSTRUCTION_FILE.sub("the documentation", text)
        if cleaned != text:
            path.write_text(cleaned)
    return target


def count(runner, code, name, model, scoped=False):
    """Return the confirmed violations in `code`, a directory that is only read. `scoped` limits them to CHANGE.patch."""
    shutil.copy2(RULES, code / "RULES.md")
    wording = prompts.load("counter")
    scope = f"\n\n{wording['Scope']}" if scoped else ""

    def ask(step, prompt, schema, cap):
        return runner.run(Request(f"{name}/{step}", prompt, model, READ_TOOLS, cap, schema), code).answer

    claims = []
    for number in range(1, FINDERS + 1):
        found = ask(f"finder{number}", wording["Finder"] + scope, CLAIMS, FINDER_CAP_USD)
        claims += [Claim(**claim) for claim in found["claims"]]
    distinct = claims
    if len(claims) > 1:
        numbered = "\n".join(f"{i}. {claim.describe()}" for i, claim in enumerate(claims))
        answer = ask("merger", f"{wording['Merger']}\n\n{numbered}", GROUPS, MERGER_CAP_USD)
        distinct = _one_per_group(claims, answer["groups"])
    confirmed = []
    for number, claim in enumerate(distinct):
        prompt = f"{wording['Checker']}{scope}\n\nThe claim: {claim.describe()}"
        if ask(f"checker{number}", prompt, ANSWER, CHECKER_CAP_USD)["answer"] == "yes":
            confirmed.append(claim)
    return confirmed


def _one_per_group(claims, groups):
    if sorted(i for group in groups for i in group) != list(range(len(claims))):
        raise ValueError(f"the merger lost or repeated a claim: {json.dumps(groups)}")
    return [claims[min(group)] for group in groups if group]
