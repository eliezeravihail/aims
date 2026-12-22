"""Builds one program in one arm: every stage, two sessions each, continuing from the arm's own code."""
import shutil
from dataclasses import dataclass
from pathlib import Path

import prompts
from benchmark import STAGES
from session import WRITE_TOOLS, Request

RULES = Path(__file__).resolve().parent.parent / "RULES.md"
SESSION_CAP_USD = 10.0


@dataclass(frozen=True)
class Arm:
    name: str
    wording: str            # its file in prompts/
    sees_rules: tuple       # for session 1 and session 2


ARMS = {arm.name: arm for arm in (
    Arm("A", "A-attached", (True, True)),
    Arm("B", "B-goal-before", (True, False)),
    Arm("C", "C-goal-after", (False, True)),
)}


def build(runner, benchmark, task, arm, model, home):
    """Return the finished program's directory. A build that was interrupted continues after its last session."""
    wording = prompts.load(arm.wording)
    common = prompts.load("common")["Added to the start of every building session, in all arms"]
    previous = None
    for stage in range(1, STAGES + 1):
        for number, sees_rules in enumerate(arm.sees_rules, 1):
            finished = home / f"stage{stage}-session{number}"
            if not finished.exists():
                work = _workspace(home / "work", previous, benchmark.specification(task, stage), sees_rules)
                request = Request(name=f"{home.name}/stage{stage}-session{number}", model=model, tools=WRITE_TOOLS,
                                  prompt=f"{common}\n\n{wording[f'Session {number}']}", cap_usd=SESSION_CAP_USD)
                runner.run(request, work)
                work.rename(finished)
            previous = finished
    return previous


def _workspace(work, previous, specification, sees_rules):
    """A fresh copy of the last session's result, holding exactly the instructions this session may see."""
    if work.exists():
        shutil.rmtree(work)
    if previous:
        shutil.copytree(previous, work, symlinks=True)
    else:
        work.mkdir(parents=True)
    (work / "SPEC.md").write_text(specification)
    (work / "RULES.md").unlink(missing_ok=True)
    if sees_rules:
        shutil.copy2(RULES, work)
    return work
