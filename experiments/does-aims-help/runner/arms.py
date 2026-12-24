"""Builds a program in one of the two arms: four sessions, each continuing from the last one's files."""
import shutil
from dataclasses import dataclass
from pathlib import Path

import prompts
from session import WRITE_TOOLS, Request

AIMS = Path(__file__).resolve().parents[3] / "skills" / "aims-guide"
CAP_USD = 8.0
GIVEN = ("SPEC.md", "method")       # what a session is given and the finished program does not keep


@dataclass(frozen=True)
class Arm:
    name: str
    method: tuple       # for each session, the files of aims it gets

    @property
    def sessions(self):
        return [f"{self.name}-{number}" for number in range(1, len(self.method) + 1)]


DESIGN = ("references/design-principles.md", "references/rules-objects.md", "assets/level_map.py")
REVIEW = DESIGN + ("references/review.md", "references/review-panel.md", "references/measurement.md")
CHECK = ("references/rules-check.md", "references/rules-objects.md", "references/rules-clean-architecture.md",
         "references/rules-code-smells.md", "references/rules-clean-code.md", "references/rules-security.md")
ARMS = {arm.name: arm for arm in (
    Arm("aims", (DESIGN, REVIEW, DESIGN, CHECK)),
    Arm("plain", ((), (), (), ())),
)}


def build(runner, requirement, arm, model, home):
    """Return the finished program's directory. A build that was interrupted continues after its last session."""
    previous = None
    for wording, files in zip(arm.sessions, arm.method):
        finished = home / wording
        if not finished.exists():
            work = _workspace(home / "work", previous, requirement, files)
            prompt = f"{prompts.building('goal')}\n\n{prompts.load(wording)}"
            runner.run(Request(f"{home.name}/{wording}", prompt, model, WRITE_TOOLS, CAP_USD), work)
            work.rename(finished)
        previous = finished
    return _hand_over(previous, home / "program")


def _workspace(work, previous, requirement, files):
    """A fresh copy of the last session's result, with the instructions that this session may see."""
    if work.exists():
        shutil.rmtree(work)
    if previous:
        shutil.copytree(previous, work, symlinks=True)
    else:
        work.mkdir(parents=True)
    _remove_given(work)
    (work / "SPEC.md").write_text(requirement)
    for name in files:
        (work / "method").mkdir(exist_ok=True)
        shutil.copy2(AIMS / name, work / "method")
    return work


def _hand_over(finished, target):
    """The program as the strangers get it: with what its builder wrote, without what the builder was given."""
    if not target.exists():
        half = target.with_name("half")
        shutil.rmtree(half, ignore_errors=True)
        shutil.copytree(finished, half, symlinks=True)
        _remove_given(half)
        half.rename(target)
    return target


def _remove_given(folder):
    (folder / "SPEC.md").unlink(missing_ok=True)
    shutil.rmtree(folder / "method", ignore_errors=True)
