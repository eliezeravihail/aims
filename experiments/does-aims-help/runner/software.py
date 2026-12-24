"""The pinned SlopCodeBench tasks: their specifications, their hidden tests, and what the tests feed a program."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass
from pathlib import Path

COMMIT = "9cd9ca3a51c3d3e2a99d2488a25baf73a2204451"
PYTHON = "3.12"
BUILT = 2               # the builders get stages 1 to 2 as one requirement
CHANGES = (3, 4, 5)     # the strangers add these
TEST_TOOLS = ("pytest", "pytest-timeout", "pytest-json-ctrf", "pytest-json-report", "jsonschema", "deepdiff")
MARKERS = "[pytest]\nmarkers =\n    error: x\n    functionality: x\n    regression: x\n"
RECORDER = Path(__file__).resolve().with_name("recorder.py")
TEST_SECONDS = 60


@dataclass(frozen=True)
class Task:
    name: str
    entry: str                  # the file the program is started from, without its extension
    test_packages: tuple = ()


class Benchmark:
    """`known` keeps, for every task and stage, the tests that the reference solution passes here; only those count."""

    def __init__(self, checkout, known):
        self._root = Path(checkout).resolve()
        self._known = Path(known)
        found = subprocess.run(["git", "-C", str(self._root), "rev-parse", "HEAD"],
                               check=True, capture_output=True, text=True).stdout.strip()
        if found != COMMIT:
            raise ValueError(f"{self._root} is at {found}, not at the pinned {COMMIT}")

    def specification(self, task, stage):
        """The stage's text, with the program's name filled in and the benchmark's own notice removed."""
        text = (self._root / task.name / f"checkpoint_{stage}.md").read_text()
        text = re.sub(r"\A\s*<!--.*?-->\s*", "", text, flags=re.S)
        text = text.replace("%%%ENTRYPOINT:entry_file%%%", f"{task.entry}.py")
        return text.replace("%%%ENTRYPOINT:entry_command%%%", f"python {task.entry}.py")

    def requirement(self, task):
        """What the builders get: the first stages as one text."""
        return "\n\n".join(self.specification(task, stage) for stage in range(1, BUILT + 1))

    def reference(self, task, stage):
        return self._root / task.name / "solutions" / f"checkpoint_{stage}"

    def valid_tests(self, task, stage):
        """Of the tests for this stage and before it, those that a right program can pass on this machine."""
        kept = self._known / f"{task.name}-{stage}.json"
        if not kept.exists():
            results = self._run_tests(task, stage, self.reference(task, stage))
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_text(json.dumps(sorted(name for name, passed in results.items() if passed), indent=0))
        return set(json.loads(kept.read_text()))

    def pass_rate(self, task, stage, program):
        valid = self.valid_tests(task, stage)
        results = self._run_tests(task, stage, program)
        return sum(results.get(name, False) for name in valid) / len(valid)

    def cases(self, task):
        """What the tests of the built stages feed the program: arguments, typed input and files. Each once."""
        kept = self._known / f"{task.name}-cases.json"
        if not kept.exists():
            with tempfile.TemporaryDirectory(dir="/var/tmp") as folder:
                self._run_tests(task, BUILT, self.reference(task, BUILT), cases=Path(folder))
                found = {path.read_text() for path in Path(folder).glob("*.json")}
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_text(json.dumps([json.loads(text) for text in sorted(found)]))
        return json.loads(kept.read_text())

    def _run_tests(self, task, stage, program, cases=None):
        """{test: passed}. With `cases`, what the program is given is written there."""
        with tempfile.TemporaryDirectory(dir="/var/tmp") as folder:
            tmp = Path(folder)
            copy, tests, report, own = tmp / "program", tmp / "tests", tmp / "report.xml", tmp / "each"
            copy_program(program, copy)
            self._copy_tests(task, stage, tests)
            python = environment(copy, tmp / "venv")
            (tmp / "pytest.ini").write_text(MARKERS)
            scratch = tmp / "scratch"
            scratch.mkdir()
            start = f"{python} {copy / task.entry}.py"
            if cases:
                start = f"{python} {RECORDER} {cases} {own} {start}"
            packages = [f"--with={p}" for p in TEST_TOOLS + task.test_packages]
            run = subprocess.run(
                ["uvx", "--python", PYTHON, *packages, "pytest", "-q", "-c", str(tmp / "pytest.ini"), f"--rootdir={tmp}",
                 f"--basetemp={own}", "-p", "no:cacheprovider", f"--timeout={TEST_SECONDS}", f"--junitxml={report}",
                 f"--entrypoint={start}", f"--checkpoint=checkpoint_{stage}", str(tests)],
                cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                env={**os.environ, "TMPDIR": str(scratch)})
            if run.returncode not in (0, 1):    # 0: all passed, 1: some failed; anything else did not run them
                raise RuntimeError(f"{task.name}: the hidden tests did not run: {(run.stdout + run.stderr)[-800:]}")
            return _results(report)

    def _copy_tests(self, task, stage, target):
        source = self._root / task.name / "tests"
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "test_checkpoint_*.py"))
        for number in range(1, stage + 1):
            shutil.copy2(source / f"test_checkpoint_{number}.py", target)


def copy_program(program, target):
    shutil.copytree(program, target, symlinks=True,
                    ignore=shutil.ignore_patterns(".venv", "venv", ".git", "__pycache__", ".pytest_cache"))
    return target


def environment(program, venv):
    """A clean environment holding only what the program itself declares. Returns its interpreter."""
    subprocess.run(["uv", "venv", "-q", "--python", PYTHON, str(venv)], check=True)
    python = venv / "bin" / "python"
    needs = program / "requirements.txt"
    if needs.exists():
        done = subprocess.run(["uv", "pip", "install", "-q", "--python", str(python), "-r", str(needs)],
                              capture_output=True, text=True)
        if done.returncode:             # the program then fails its tests, as it would for a user
            print(f"warning: requirements.txt does not install: {done.stderr[-300:]}")
    return python


def _results(report):
    results = {}
    for case in ElementTree.parse(report).getroot().iter("testcase"):
        if case.find("skipped") is None:
            passed = case.find("failure") is None and case.find("error") is None
            results[f"{case.get('classname')}::{case.get('name')}"] = passed
    if not results:
        raise RuntimeError(f"{report}: no test ran")
    return results
