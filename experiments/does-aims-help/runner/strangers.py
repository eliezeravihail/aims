"""The four measures. In each a session that knows nothing of how the program was made does some work, and a run checks it."""
import ast
import json
import random
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import faults
import prompts
from replay import installed, steady
from session import READ_TOOLS, WRITE_TOOLS, Request
from software import CHANGES, copy_program

QUESTIONS = 20
FAULTS = 6
FORBIDDEN = 10
CAP_USD = 4.0
SHORT_ANSWER, SHORT_CALL = 1000, 4000        # characters: a question must be about the program, not about patience
CHECKED_CALLS = 60                          # how many calls show whether a repaired program is itself again
ATTACK_SECONDS = 30
PRIVATE = re.compile(r"^_(?!_)")
BACK_DOORS = {"getattr", "setattr", "delattr", "vars", "exec", "eval", "__import__"}
BACK_DOOR_MODULES = {"gc", "inspect", "importlib", "ctypes", "mock"}
BACK_DOOR_NAMES = {"__dict__", "__setattr__", "__delattr__", "__class__"}

FORETOLD = {"type": "object", "required": ["answers"], "properties": {"answers": {"type": "array", "items": {
    "type": "object", "required": ["number", "exit_code", "output", "files"], "properties": {
        "number": {"type": "integer"}, "exit_code": {"type": "integer"}, "output": {"type": "string"},
        "files": {"type": "array", "items": {"type": "object", "required": ["name", "text"], "properties": {
            "name": {"type": "string"}, "text": {"type": "string"}}}}}}}}}
NEVER = {"type": "object", "required": ["never"], "properties": {"never": {
    "type": "array", "minItems": FORBIDDEN, "maxItems": FORBIDDEN, "items": {"type": "string"}}}}
JUDGED = {"type": "object", "required": ["attacks"], "properties": {"attacks": {"type": "array", "items": {
    "type": "object", "required": ["number", "happened", "why"], "properties": {
        "number": {"type": "integer"}, "happened": {"type": "string", "enum": ["yes", "no"]}, "why": {"type": "string"}}}}}}


@dataclass(frozen=True)
class Strangers:
    """Everything the four measures share. `home` keeps the work of one task's strangers."""
    runner: object
    benchmark: object
    model: str
    home: Path

    def measure(self, task, program, name):
        """The four results for one program, each a share between 0 and 1, more is better."""
        return {"understand": self.understand(task, program, name), "change": self.change(task, program, name),
                "maintain": self.maintain(task, program, name), "separate": self.separate(task, program, name)}

    # -- easy to understand ---------------------------------------------------------------------------------

    def understand(self, task, program, name):
        cases = self.questions(task)
        with installed(program, task.entry) as copy:
            answers = copy.answers(cases)
        folder = self._copy(program, f"{name}/understand")
        (folder / "QUESTIONS.md").write_text("\n\n".join(show(case, number, task) for number, case in enumerate(cases, 1)))
        found = self._ask(f"{name}/understand", prompts.load("understand"), READ_TOOLS, folder, FORETOLD)
        foretold = {a["number"]: a for a in found["answers"]}
        right = [number in foretold and answer.foretold_by(foretold[number]["exit_code"], foretold[number]["output"],
                                                           {f["name"].removeprefix("./"): f["text"] for f in foretold[number]["files"]})
                 for number, answer in enumerate(answers, 1)]
        return sum(right) / len(right)

    def questions(self, task):
        """The same for both arms: drawn by lot from the calls that the reference solution answers briefly."""
        kept = self.home / task.name / "questions.json"
        if not kept.exists():
            with installed(self.benchmark.reference(task, 2), task.entry) as copy:
                found = [case for case, answer in steady(copy, self.benchmark.cases(task))
                         if 0 < answer.length <= SHORT_ANSWER and len(show(case, 0, task)) <= SHORT_CALL]
            if len(found) < QUESTIONS:
                raise ValueError(f"{task.name}: only {len(found)} calls can be asked about")
            _save(kept, random.Random(task.name).sample(found, QUESTIONS))
        return json.loads(kept.read_text())

    # -- easy to change -------------------------------------------------------------------------------------

    def change(self, task, program, name):
        shares, previous = [], program
        for stage in CHANGES:
            given = {"SPEC.md": self.benchmark.specification(task, stage)}
            previous = self._worked_on(previous, f"{name}/change{stage}", "change", given)
            shares.append(self.benchmark.pass_rate(task, stage, previous))
        return sum(shares) / len(shares)

    # -- easy to maintain -----------------------------------------------------------------------------------

    def maintain(self, task, program, name):
        with installed(program, task.entry) as copy:
            calls = steady(copy, _some(self.benchmark.cases(task), CHECKED_CALLS, task.name))
            cases, right = [c for c, _ in calls], [a for _, a in calls]
            chosen = self._draw_faults(program, copy, cases, right, task.name)
        repaired = 0
        for number, (fault, shown, wrong) in enumerate(chosen, 1):
            given = {"SYMPTOM.md": _symptom(cases[shown], right[shown], wrong, task)}
            finished = self._worked_on(program, f"{name}/fault{number}", "repair", given, fault)
            with installed(finished, task.entry) as copy:
                repaired += copy.answers(cases) == right
        return repaired / len(chosen)

    @staticmethod
    def _draw_faults(program, copy, cases, right, seed):
        """Faults that some calls notice, but not most of them, each in a line of its own."""
        order = faults.possible(program)
        random.Random(seed).shuffle(order)
        chosen, lines = [], set()
        for fault in order:
            if len(chosen) == FAULTS:
                break
            if (fault.file, fault.line) in lines:
                continue
            path = copy.folder / fault.file
            sound = path.read_bytes()
            fault.put_into(copy.folder)
            answers = copy.answers(cases)
            path.write_bytes(sound)
            differ = [i for i, (a, b) in enumerate(zip(answers, right)) if a != b]
            if differ and len(differ) <= len(cases) / 2:
                shown = min(differ, key=lambda i: len(json.dumps(cases[i])))
                chosen.append((fault, shown, answers[shown]))
                lines.add((fault.file, fault.line))
        if len(chosen) < FAULTS:
            raise ValueError(f"only {len(chosen)} faults that the calls notice")
        return chosen

    # -- separated and safe ---------------------------------------------------------------------------------

    def separate(self, task, program, name):
        never = self.never(task)
        listed = "\n".join(f"{number}. {text}" for number, text in enumerate(never, 1))
        folder = self._worked_on(program, f"{name}/attack", "attack", {"NEVER.md": listed})
        shown = self._copy(program, f"{name}/judged")
        (shown / "NEVER.md").write_text(listed)
        ran = self._run_attacks(program, task, folder / "attacks", shown / "attacks")
        if not ran:
            return 1.0
        judged = self._ask(f"{name}/judge", prompts.load("judge"), READ_TOOLS, shown, JUDGED)
        broken = {a["number"] for a in judged["attacks"] if a["happened"] == "yes"} & ran
        return 1 - len(broken) / FORBIDDEN

    def never(self, task):
        """What must never happen, from the requirement alone; the same for both arms."""
        kept = self.home / task.name / "never.json"
        if not kept.exists():
            folder = self.home / task.name / "never"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "SPEC.md").write_text(self.benchmark.requirement(task))
            _save(kept, self._ask(f"{task.name}/never", prompts.load("never"), READ_TOOLS, folder, NEVER)["never"])
        return json.loads(kept.read_text())

    @staticmethod
    def _run_attacks(program, task, written, shown):
        """Run each allowed attack on an untouched copy; leave it with its output for the judge. Returns their numbers."""
        shown.mkdir()
        ran = set()
        for number in range(1, FORBIDDEN + 1):
            attack = written / f"attack_{number:02}.py"
            if not attack.exists() or uses_back_door(attack.read_text()):
                continue
            with installed(program, task.entry) as copy:
                (copy.folder / "attacks").mkdir(exist_ok=True)
                shutil.copy2(attack, copy.folder / "attacks")
                try:
                    done = subprocess.run([str(copy.python), "-c", f"import runpy, sys; sys.path.insert(0, '.'); "
                                           f"runpy.run_path('attacks/{attack.name}', run_name='__main__')"], cwd=copy.folder,
                                          capture_output=True, text=True, errors="replace", timeout=ATTACK_SECONDS)
                except subprocess.TimeoutExpired:
                    continue
            shutil.copy2(attack, shown)
            (shown / f"attack_{number:02}.txt").write_text(f"exit code {done.returncode}\n\n{done.stdout}\n{done.stderr[-2000:]}")
            ran.add(number)
        return ran

    # -------------------------------------------------------------------------------------------------------

    def _worked_on(self, program, name, wording, given, fault=None):
        """A copy of the program after one session worked on it, without the texts the session was given."""
        finished = self.home / "done" / name
        if not finished.exists():
            folder = self._copy(program, name)
            if fault:
                fault.put_into(folder)
            for file, text in given.items():
                (folder / file).write_text(text)
            self._ask(name, prompts.building(wording), WRITE_TOOLS, folder)
            for file in given:
                (folder / file).unlink(missing_ok=True)
            finished.parent.mkdir(parents=True, exist_ok=True)
            folder.rename(finished)
        return finished

    def _copy(self, program, name):
        folder = self.home / "work" / name
        shutil.rmtree(folder, ignore_errors=True)
        folder.parent.mkdir(parents=True, exist_ok=True)
        return copy_program(program, folder)

    def _ask(self, name, prompt, tools, folder, schema=None):
        return self.runner.run(Request(name, prompt, self.model, tools, CAP_USD, schema), folder).answer


def uses_back_door(script):
    """Whether an attack reaches for something private, or replaces parts of the program instead of using them."""
    try:
        tree = ast.parse(script)
    except SyntaxError:
        return True
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and (PRIVATE.match(node.attr) or node.attr in BACK_DOOR_NAMES):
            return True
        if isinstance(node, ast.Name) and node.id in BACK_DOORS:
            return True
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            parts = {part for alias in node.names for part in alias.name.split(".")} | set((getattr(node, "module", None) or "").split("."))
            if parts & BACK_DOOR_MODULES or any(PRIVATE.match(part) for part in parts):
                return True
    return False


def show(case, number, task):
    """One call, as a person would describe it."""
    text = f"## {number}\n\nCommand, run in `{case['folder']}`:\n\n    python {task.entry}.py {' '.join(map(repr, case['arguments']))}\n"
    if case["input"]:
        text += f"\nTyped into it:\n\n{_quoted(case['input'])}\n"
    for name, content in case["files"].items():
        text += f"\nFile `{name}`:\n\n{_quoted(content)}\n"
    return text


def _symptom(case, right, wrong, task):
    parts = [show(case, "What was run", task).replace("## What was run", "# What was run"),
             f"# What it should answer\n\nExit code {right.code}\n\n{_quoted(right.said)}",
             f"# What it answers now\n\nExit code {wrong.code}\n\n{_quoted(wrong.said)}"]
    for name in sorted(set(right.files) | set(wrong.files)):
        if right.files.get(name) != wrong.files.get(name):
            parts.append(f"# File `{name}`\n\nShould be:\n\n{_quoted(right.files.get(name, '(not written)'))}\n\n"
                         f"Is now:\n\n{_quoted(wrong.files.get(name, '(not written)'))}")
    return "\n\n".join(parts) + "\n\n`{ROOT}` stands for the folder that holds the files.\n"


def _quoted(text):
    return "\n".join(f"    {line}" for line in text.split("\n"))


def _some(items, number, seed):
    return items if len(items) <= number else random.Random(seed).sample(items, number)


def _save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1))
