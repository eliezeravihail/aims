"""Free checks, with a stand-in for the model. Needs root, for the private mounts, and uv.

    python3 -m unittest -v test_runner
"""
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import run  # first: it says where the shared modules are
import arms
import decide
import faults
import reported
from budget import Budget
from replay import Answer, installed, steady
from session import Runner
from software import Task
from strangers import FAULTS, Strangers, uses_back_door

SHOP = '''import sys
from stock import Stock


def main():
    stock = Stock(10)
    for word in sys.argv[1:]:
        if word.startswith("-"):
            stock.take(int(word[1:]))
        else:
            stock.add(int(word))
    if stock.left > 100 or stock.left == 7:
        print("full", stock.left)
        return 3
    print("left", stock.left + 0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''
STOCK = '''class Stock:
    def __init__(self, left):
        self.left = left

    def add(self, count):
        if count > 50:
            raise ValueError("too many")
        self.left += count

    def take(self, count):
        if count > self.left:
            raise ValueError("not there")
        self.left -= count
'''
CASES = [{"arguments": [f"{a}", f"-{b}"], "input": "", "folder": ".", "files": {}} for a in (1, 5, 50, 51, -5, -11) for b in (1, 2, 4, 6, 8, 11, 59, 61)] + [
    {"arguments": ["50", "50", f"-{b}"], "input": "", "folder": ".", "files": {}} for b in (1, 2, 9, 10, 11)]

# Answers as the real command does. What it does depends on the wording it gets.
STAND_IN = '''#!/usr/bin/env python3
import json, os, re, sys
prompt, args = sys.stdin.read(), sys.argv
schema = json.loads(args[args.index("--json-schema") + 1]) if "--json-schema" in args else None
event = {"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.5, "result": "done"}
wanted = list(schema["properties"])[0] if schema else None
see = {"files": sorted(os.listdir(".")), "method": sorted(os.listdir("method")) if os.path.isdir("method") else []}
if wanted == "answers":       # right about odd questions only
    event["structured_output"] = {"answers": [{"number": n, "exit_code": 0, "output": "", "files": []} for n in range(1, 21)]}
elif wanted == "never":
    event["structured_output"] = {"never": [f"never {n}" for n in range(10)]}
elif wanted == "attacks":
    found = [int(f[7:9]) for f in os.listdir("attacks") if f.endswith(".txt")]
    event["structured_output"] = {"attacks": [{"number": n, "happened": "yes", "why": "x"} for n in found + [9]]}
elif wanted == "findings":
    assert not os.path.exists("code/DESIGN.md")
    event["structured_output"] = {"findings": [{"file": "a", "rule": "S1", "severity": s, "evidence": "x"} for s in ("high", "low")]}
elif wanted == "text":
    event["structured_output"] = {"text": "thing T1: ok | Stock\\nobject Stock: thing | -\\n1 top    Shop\\n2 low    Stock\\nShop (1) -> Stock (2)    stock"}
elif "NEVER.md" in prompt:
    os.mkdir("attacks")
    open("attacks/attack_01.py", "w").write("from stock import Stock\\ns = Stock(1)\\ns.left = -5\\nprint(s.left)")
    open("attacks/attack_02.py", "w").write("from stock import Stock\\nprint(Stock(1)._x)")
elif "SYMPTOM.md" in prompt:
    text = open("SYMPTOM.md").read()
    assert "What it should answer" in text
    if REPAIRS: 
        import shutil
        for name in ("shop.py", "stock.py"): shutil.copy(SOUND + "/" + name, name)
else:
    open("log.jsonl", "a").write(json.dumps(see) + "\\n")
    if "design" in prompt and not os.path.exists("DESIGN.md"): open("DESIGN.md", "w").write("a design")
print(json.dumps({"type": "system"})); print(json.dumps(event))
'''


class Bench:
    """A benchmark of one tiny task."""

    def __init__(self, program):
        self._program = program

    def requirement(self, task):
        return "a shop"

    def specification(self, task, stage):
        return f"stage {stage}"

    def reference(self, task, stage):
        return self._program

    def cases(self, task):
        return CASES

    def pass_rate(self, task, stage, program):
        assert not (program / "SPEC.md").exists()
        return stage / 10


class RunnerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir="/var/tmp")
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.shop = self.home / "shop"
        self.shop.mkdir()
        (self.shop / "shop.py").write_text(SHOP)
        (self.shop / "stock.py").write_text(STOCK)
        (self.shop / "test_shop.py").write_text("assert 1 < 2\n")
        self.task = Task("toy", "shop")

    def runner(self, repairs=False):
        sound = Path(tempfile.mkdtemp(dir="/var/lib"))      # not hidden, unlike everything under home
        self.addCleanup(subprocess.run, ["rm", "-r", str(sound)])
        for name in ("shop.py", "stock.py"):
            (sound / name).write_bytes((self.shop / name).read_bytes())
        claude = self.home / "claude"
        claude.write_text(STAND_IN.replace("REPAIRS", str(repairs)).replace("SOUND", repr(str(sound))))
        claude.chmod(claude.stat().st_mode | stat.S_IXUSR)
        secrets = self.home / "secrets"
        secrets.mkdir(exist_ok=True)
        return Runner(Budget(self.home / "ledger.jsonl", 1000), self.home / "sessions", [secrets], str(claude))

    def strangers(self, **options):
        return Strangers(self.runner(**options), Bench(self.shop), "m", self.home / "strangers")

    # -- the arms -------------------------------------------------------------------------------------------

    def test_only_the_aims_arm_gets_the_method_and_neither_hands_it_over(self):
        for name, sees in (("aims", True), ("plain", False)):
            with self.subTest(name):
                program = arms.build(self.runner(), "a shop", arms.ARMS[name], "m", self.home / name)
                log = [json.loads(line) for line in (program / "log.jsonl").read_text().splitlines()]
                self.assertEqual([bool(s["method"]) for s in log], [sees] * 4)
                self.assertTrue(all("SPEC.md" in s["files"] for s in log))
                self.assertEqual(sorted(p.name for p in program.iterdir()), ["DESIGN.md", "log.jsonl"])

    # -- replay ---------------------------------------------------------------------------------------------

    def test_answers_are_compared_without_spacing_and_key_order(self):
        answer = Answer(0, '{"a": 1, "b": [2]}\nplain  text\n', {"f": "x y"})
        self.assertTrue(answer.foretold_by(0, '{"b":[2],"a":1}\nplain text', {"f": "x  y"}))
        self.assertFalse(answer.foretold_by(1, '{"b":[2],"a":1}\nplain text', {"f": "x y"}))
        self.assertFalse(answer.foretold_by(0, '{"b":[2],"a":1}\nplain text', {}))

    def test_a_call_finds_its_files_and_changes_are_seen(self):
        (self.shop / "shop.py").write_text("import sys, random\nt = open(sys.argv[1]).read()\nopen('out', 'w').write(t * 2)\nprint(sys.argv[1])\n"
                                           "if t == 'x': print(random.random())\n")
        cases = [{"arguments": ["{ROOT}/a/in"], "input": "", "folder": "a", "files": {"a/in": text}} for text in ("hi", "x")]
        with installed(self.shop, "shop") as copy:
            kept = steady(copy, cases)
        self.assertEqual(kept, [(cases[0], Answer(0, "{ROOT}/a/in\n", {"a/out": "hihi"}))])

    def test_the_recorder_writes_down_a_call_and_lets_it_through(self):
        from software import RECORDER
        own, cases = self.home / "each", self.home / "cases"
        (own / "test_1").mkdir(parents=True)
        cases.mkdir()
        (own / "test_1" / "in").write_text("5")
        (self.shop / "shop.py").write_text("import sys\nprint(sys.stdin.read(), sys.argv[1])\nsys.exit(4)\n")
        call = [sys.executable, str(RECORDER), str(cases), str(own), sys.executable, str(self.shop / "shop.py")]
        done = subprocess.run([*call, f"--from={own}/test_1/in"], input="typed", capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stdout), (4, f"typed --from={own}/test_1/in\n"))
        self.assertEqual([json.loads(p.read_text()) for p in cases.iterdir()], [
            {"arguments": ["--from={ROOT}/in"], "input": "typed", "folder": ".", "files": {"in": "5"}}])
        subprocess.run([*call, "/etc/hostname"], input="", capture_output=True, text=True)
        self.assertEqual(len(list(cases.iterdir())), 1)     # a file from elsewhere: passed on, not recorded

    # -- faults ---------------------------------------------------------------------------------------------

    def test_every_fault_leaves_a_program_that_can_be_read_and_spares_the_tests(self):
        found = faults.possible(self.shop)
        self.assertGreater(len(found), 12)
        self.assertEqual({f.file for f in found}, {"shop.py", "stock.py"})
        for fault in found:
            path = self.shop / fault.file
            sound = path.read_bytes()
            fault.put_into(self.shop)
            self.assertNotEqual(path.read_bytes(), sound)
            compile(path.read_bytes(), fault.file, "exec")
            path.write_bytes(sound)

    def test_faults_in_awkward_code(self):
        (self.shop / "stock.py").write_text('x = "é"; y = (1 <\n 2) and not (3 in [3])\nif not y: raise ValueError("ü" + "a")\nz = [a for a in x if a == "é" or a]\n')
        for fault in faults.possible(self.shop):
            path = self.shop / fault.file
            sound = path.read_bytes()
            fault.put_into(self.shop)
            compile(path.read_bytes(), fault.file, "exec")
            path.write_bytes(sound)

    # -- the four measures ----------------------------------------------------------------------------------

    def test_understanding_counts_right_forecasts(self):
        # the stand-in always says: exit code 0, nothing printed; the shop prints in every question asked
        self.assertEqual(self.strangers().understand(self.task, self.shop, "p"), 0)

    def test_change_is_the_mean_over_the_stages(self):
        self.assertAlmostEqual(self.strangers().change(self.task, self.shop, "p"), 0.4)

    def test_a_repair_counts_only_when_the_program_is_itself_again(self):
        self.assertEqual(self.strangers(repairs=False).maintain(self.task, self.shop, "idle"), 0)
        self.assertEqual(self.strangers(repairs=True).maintain(self.task, self.shop, "busy"), 1)
        self.assertEqual(len(list((self.home / "strangers/done/busy").iterdir())), FAULTS)

    def test_an_attack_counts_when_it_ran_by_public_ways_and_was_judged_true(self):
        # attack 1 is good, 2 uses a private name, 9 was judged but never written
        self.assertAlmostEqual(self.strangers().separate(self.task, self.shop, "p"), 0.9)

    def test_back_doors(self):
        for script in ("x._hidden", "setattr(x, 'a', 1)", "x.__dict__", "from a import _b", "import unittest.mock", "def ("):
            self.assertTrue(uses_back_door(script), script)
        for script in ("x.left = -1", "from stock import Stock\nStock(1).take(3)", "x.__class__.__name__ if False else 1".replace("__class__", "a")):
            self.assertFalse(uses_back_door(script), script)

    # -- what is only reported ------------------------------------------------------------------------------

    def test_structure(self):
        package = self.shop / "deep"
        package.mkdir()
        (package / "__init__.py").write_text("from . import a\n")
        (package / "a.py").write_text("from .b import x\n")
        (package / "b.py").write_text("from deep.a import y\nimport json\n")
        found = reported.structure(self.shop)
        self.assertEqual((found["files"], found["on_a_cycle"]), (5, 2))
        self.assertAlmostEqual(found["reach"], (2 + 1 + 3 + 2 + 2) / 25)

    def test_lines_touched(self):
        after = self.home / "after"
        after.mkdir()
        (after / "shop.py").write_text(SHOP.replace("Stock(10)", "Stock(11)"))
        (after / "test_new.py").write_text("x = 1")
        self.assertEqual(reported.touched(self.shop, after), 2 + len(STOCK.splitlines()))

    def test_the_whole_trial_and_main_run_through(self):
        """Every part together, on the toy: both commands finish, and a second start pays nothing more."""
        runner, bench = self.runner(repairs=True), Bench(self.shop)
        bench.valid_tests = lambda task, stage: {"t"}
        options = run.parse(["main", "--out", str(self.home / "out"), "--benchmark", "x", "--max-usd", "1000",
                             "--builder", "b", "--stranger", "s"])
        shop, home = self.shop, self.home

        class Toy(run.Experiment):
            def __init__(self, options):
                self.out, self._options, self.benchmark = options.out, options, bench
                options.out.mkdir(exist_ok=True)

            def pay_with(self, options):
                self._runner = Runner(Budget(options.out / "ledger.jsonl", 1000), options.out / "sessions", [home / "secrets"], str(home / "claude"))
                self._strangers = Strangers(self._runner, bench, "s", options.out / "strangers")

            def program(self, task, arm):
                super().program(task, arm)
                program = self.out / f"{task.name}-{arm}" / "program"
                for name in ("shop.py", "stock.py"):
                    (program / name).write_bytes((shop / name).read_bytes())
                return program

            def tangled(self, task, program):
                return program

        with mock.patch.multiple(run, Experiment=Toy, TRIAL=(self.task,), MAIN=(self.task, Task("toy2", "shop"))):
            run.run_trial(options)
            run.run_main(options)
            ledger = (options.out / "ledger.jsonl").read_text()
            run.run_main(options)
        self.assertEqual((options.out / "ledger.jsonl").read_text(), ledger)
        sessions = [json.loads(line)["session"] for line in ledger.splitlines()]
        self.assertEqual(len(sessions), len(set(sessions)))
        found = json.loads((options.out / "data.json").read_text())["toy"]["aims"]
        self.assertEqual({m: round(v, 2) for m, v in found.items()}, {"understand": 0, "change": 0.4, "maintain": 1, "separate": 0.9})
        self.assertGreater(json.loads((options.out / "strain.json").read_text())["toy-aims"]["usd"], 0)
        self.assertTrue(json.loads((options.out / "trial.json").read_text())["wrong"])

    def test_aims_own_measures(self):
        (self.shop / "DESIGN.md").write_text("very good")
        score = reported.rules_score(self.runner(), self.shop, "p", "m", self.home / "r")
        self.assertEqual(score["score"], 4)
        listed = reported.things_list(self.runner(), "toy", "a shop", "m", self.home / "l")
        readings = reported.object_reading(self.runner(), self.shop, "p", listed, "m", self.home / "r")
        self.assertEqual([r["rows"]["things"] for r in readings], [[0, 1]] * 2)

    # -- the decision ---------------------------------------------------------------------------------------

    def data(self, better, worse=0, by=0.1):
        leads = [by] * better + [-by] * worse + [0] * (decide.TASKS - better - worse)
        return {str(i): {"aims": {m: 0.5 + lead for m in decide.MEASURES}, "plain": {m: 0.5 for m in decide.MEASURES}}
                for i, lead in enumerate(leads)}

    def test_verdicts(self):
        for data, expected in ((self.data(10), "helps"), (self.data(9), "none"), (self.data(12, by=0.04), "none"),
                               (self.data(1, 11), "harms"), (self.data(2, 9), "none")):
            self.assertEqual(decide.verdict(data, "change"), expected)
        self.assertIn("harms change", decide.overall({"understand": "helps", "change": "harms"}))
        with self.assertRaises(ValueError):
            decide.verdict({}, "change")

    def test_the_one_look(self):
        half = dict(list(self.data(4, 2).items())[:6])
        self.assertTrue(decide.still_open(half, "change"))
        half = {str(i): {"aims": {"change": v}, "plain": {"change": 0}} for i, v in enumerate((1, 1, 1, -1, -1, -1))}
        self.assertFalse(decide.still_open(half, "change"))

    def test_step0_names_each_weak_measure(self):
        good = {"understand": 0.5, "change": 0.5, "maintain": 0.5, "separate": 0.95}
        again = {**good, "change": 0.7}
        tangled = {"understand": 0.5, "change": 0.3, "maintain": 0.3, "separate": 0.3}
        self.assertEqual(set(decide.step0(good, again, tangled, [good])), {"understand", "change", "separate"})


if __name__ == "__main__":
    unittest.main()
