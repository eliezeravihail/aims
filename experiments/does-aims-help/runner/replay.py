"""Runs a program on recorded calls and says what it answered."""
import json
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from software import copy_program, environment

SECONDS = 15
SIDE_BY_SIDE = 4
NO_ANSWER = "(no answer in time)"


@dataclass(frozen=True)
class Answer:
    code: int
    said: str
    files: dict = field(default_factory=dict)       # the text files that the call added or changed

    def foretold_by(self, code, said, files):
        """Whether someone who foretold this got it right; spacing and the order of JSON keys do not matter."""
        return (self.code == code and _plain(self.said) == _plain(said)
                and {name: _plain(text) for name, text in self.files.items()} == {name: _plain(text) for name, text in files.items()})

    @property
    def length(self):
        """How much there is to foretell beside the exit code."""
        return len(self.said.strip()) + sum(map(len, self.files.values()))


class Installed:
    """A copy of a program, ready to be called."""

    def __init__(self, program, entry, folder):
        self.folder = copy_program(program, folder / "program")
        self.python = environment(self.folder, folder / "venv")
        self._entry = entry

    def answers(self, cases):
        with ThreadPoolExecutor(SIDE_BY_SIDE) as pool:
            return list(pool.map(self.answer, cases))

    def answer(self, case):
        with tempfile.TemporaryDirectory(dir="/var/tmp") as name:
            root = Path(name).resolve()
            place(case, root)
            command = [str(self.python), str(self.folder / f"{self._entry}.py")]
            command += [a.replace("{ROOT}", str(root)) for a in case["arguments"]]
            try:
                done = subprocess.run(command, input=case["input"].replace("{ROOT}", str(root)), cwd=root / case["folder"],
                                      capture_output=True, text=True, errors="replace", timeout=SECONDS,
                                      env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            except subprocess.TimeoutExpired:
                return Answer(-1, NO_ANSWER)
            return Answer(done.returncode, done.stdout.replace(str(root), "{ROOT}"), _changed(root, case["files"]))


@contextmanager
def installed(program, entry):
    with tempfile.TemporaryDirectory(dir="/var/tmp") as folder:
        yield Installed(program, entry, Path(folder))


def place(case, root):
    """Put the call's files where it expects them."""
    (root / case["folder"]).mkdir(parents=True, exist_ok=True)
    for name, text in case["files"].items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.replace("{ROOT}", str(root)))


def steady(program, cases):
    """The calls that get the same answer twice, each with that answer."""
    once, again = program.answers(cases), program.answers(cases)
    return [(case, a) for case, a, b in zip(cases, once, again) if a == b and a.said != NO_ANSWER]


def _changed(root, before):
    found = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        name = str(path.relative_to(root))
        try:
            text = path.read_text().replace(str(root), "{ROOT}")
        except UnicodeDecodeError:
            continue
        if before.get(name) != text:
            found[name] = text
    return found


def _plain(text):
    try:
        return json.dumps(json.loads(text), sort_keys=True)
    except ValueError:
        return "\n".join(_plain_line(line) for line in text.split("\n") if line.strip())


def _plain_line(line):
    try:
        return json.dumps(json.loads(line), sort_keys=True)
    except ValueError:
        return " ".join(line.split())
