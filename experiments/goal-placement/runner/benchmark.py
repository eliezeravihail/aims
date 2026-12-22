"""The pinned SlopCodeBench tasks: their specifications as an agent sees them, and their hidden tests."""
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass
from pathlib import Path

from session import PYTHON

COMMIT = "9cd9ca3a51c3d3e2a99d2488a25baf73a2204451"
STAGES = 3
TEST_TOOLS = ("pytest", "pytest-timeout", "pytest-json-ctrf", "pytest-json-report", "jsonschema", "deepdiff")


@dataclass(frozen=True)
class Task:
    """What the task's own config.yaml says, for the parts used here."""
    name: str
    entry: str                          # the file the program is started from, without its extension
    test_packages: tuple = ()
    tested_stages: tuple = (1, 2, 3)    # whose tests must pass after the last stage


MAIN = (
    Task("database_migration", "migration_tool"),
    Task("dynamic_config_service_api", "config_server", ("httpx",), tested_stages=(3,)),
    Task("file_merger", "merge_files", ("pyyaml", "pyarrow")),
    Task("file_query_tool", "query_files", ("pyyaml", "pyarrow")),
    Task("layered_config_synthesizer", "synth_configs", ("pyyaml",)),
    Task("log_query", "logql"),
    Task("pwd_manager", "pwd_manager", ("pexpect",)),
    Task("trajectory_api", "trajectory_api"),
)
TRIAL = (
    Task("mvvault", "mvault", ("httpx", "beautifulsoup4")),
    Task("circuit_eval", "circopt"),
)


class Benchmark:
    def __init__(self, checkout):
        self._root = Path(checkout).resolve()
        found = subprocess.run(["git", "-C", str(self._root), "rev-parse", "HEAD"],
                               check=True, capture_output=True, text=True).stdout.strip()
        if found != COMMIT:
            raise ValueError(f"{self._root} is at {found}, not at the pinned {COMMIT}")

    @property
    def root(self):
        return self._root

    def specification(self, task, stage):
        """The stage's text, with the program's name filled in and the benchmark's own notice removed."""
        text = (self._root / task.name / f"checkpoint_{stage}.md").read_text()
        text = re.sub(r"\A\s*<!--.*?-->\s*", "", text, flags=re.S)
        text = text.replace("%%%ENTRYPOINT:entry_file%%%", f"{task.entry}.py")
        return text.replace("%%%ENTRYPOINT:entry_command%%%", f"python {task.entry}.py")

    def reference_solution(self, task):
        return self._root / task.name / "solutions" / f"checkpoint_{STAGES}"

    def pass_rate(self, task, program):
        """Share of the hidden tests that a copy of `program` passes after the last stage."""
        with tempfile.TemporaryDirectory() as tmp:
            copy, tests, report = Path(tmp, "program"), Path(tmp, "tests"), Path(tmp, "report.xml")
            shutil.copytree(program, copy, ignore=shutil.ignore_patterns(".venv", ".git", "__pycache__"))
            self._copy_tests(task, tests)
            python = _environment(copy, Path(tmp, "venv"))
            packages = [f"--with={p}" for p in TEST_TOOLS + task.test_packages]
            Path(tmp, "pytest.ini").write_text(
                "[pytest]\nmarkers =\n    error: x\n    functionality: x\n    regression: x\n")
            run = subprocess.run(
                ["uvx", "--python", PYTHON, *packages, "pytest", "-q", "-c", str(Path(tmp, "pytest.ini")),
                 f"--rootdir={tmp}", "-p", "no:cacheprovider", "--timeout=120", f"--junitxml={report}",
                 f"--entrypoint={python} {copy / task.entry}.py", f"--checkpoint=checkpoint_{STAGES}", str(tests)],
                cwd=copy, capture_output=True, text=True)
            if run.returncode not in (0, 1):    # 0: all passed, 1: some failed; anything else did not run them
                raise RuntimeError(f"{task.name}: the hidden tests did not run: {(run.stdout + run.stderr)[-800:]}")
            return _share_passed(report)

    def _copy_tests(self, task, target):
        others = shutil.ignore_patterns("__pycache__", "test_checkpoint_*.py")
        shutil.copytree(self._root / task.name / "tests", target, ignore=others)
        for stage in task.tested_stages:
            shutil.copy2(self._root / task.name / "tests" / f"test_checkpoint_{stage}.py", target)


def _environment(program, venv):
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


def _share_passed(report):
    suites = list(ElementTree.parse(report).getroot().iter("testsuite"))
    total = sum(int(s.get("tests")) - int(s.get("skipped")) for s in suites)
    bad = sum(int(s.get("failures")) + int(s.get("errors")) for s in suites)
    if not total:
        raise RuntimeError(f"{report}: no test ran")
    return (total - bad) / total
