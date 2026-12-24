"""Free checks of the runner, with a stand-in for the model. Needs root, for the private mounts.

    python3 -m unittest -v test_runner
"""
import json
import stat
import tempfile
import unittest
from pathlib import Path

import arms
import counter
import planted
import prompts
import run
from benchmark import STAGES, Task
from budget import Budget, BudgetReached
from session import READ_TOOLS, Request, Runner, SessionFailed

# Answers like the real command. As a builder it logs what it can see; as a judge it reports one real and one false claim.
STAND_IN = '''#!/usr/bin/env python3
import json, os, sys
prompt, args = sys.stdin.read(), sys.argv
schema = json.loads(args[args.index("--json-schema") + 1]) if "--json-schema" in args else None
event = {"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.5, "result": "done"}
if schema is None:
    seen = {"cwd": os.getcwd(), "files": sorted(os.listdir(".")), "tmp": os.listdir("/tmp"), "python": sys.version_info[:2],
            "secret": os.path.exists(%(secret)r), "spec": open("SPEC.md").read(), "goal": "only goal" in prompt}
    with open("log.jsonl", "a") as f: f.write(json.dumps(seen) + "\\n")
    open("/tmp/left-behind", "w").close()
    open("app.py", "w").write("# as RULES.md asks\\nx = 1\\n")
    if "only goal" in prompt and "design" in prompt: open("DESIGN.md", "w").write("a design")
elif "claims" in schema["properties"]:
    claim = {"file": "app.py", "line": 2, "rule": 12, "problem": "real", "change": "remove"}
    event["structured_output"] = {"claims": [claim, {**claim, "problem": "false"}]}
elif "groups" in schema["properties"]:
    event["structured_output"] = {"groups": [[0, 2], [1, 3]]}
else:
    event["structured_output"] = {"answer": "no" if "false" in prompt else "yes", "lines": "2"}
if "FAIL" in prompt: event.update(is_error=True, subtype="error_during_execution")
if "CAP" in prompt: event.update(is_error=True, subtype="error_max_budget_usd")
if "LEAK" in prompt: event["result"] = "see slop-code-bench"
print(json.dumps({"type": "system"})); print(json.dumps(event))
'''


class Specs:
    def specification(self, task, stage):
        return f"stage {stage}"


class RunnerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir="/var/tmp")
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        secrets = self.home / "secrets"
        secrets.mkdir()
        (secrets / "answer").touch()
        self.claude = self.home / "claude"
        self.claude.write_text(STAND_IN % {"secret": str(secrets / "answer")})
        self.claude.chmod(self.claude.stat().st_mode | stat.S_IXUSR)
        self.secrets = secrets
        self.runner = self.make_runner(1000)

    def make_runner(self, limit):
        return Runner(Budget(self.home / "ledger.jsonl", limit), self.home / "sessions",
                      [self.secrets, self.secrets / "answer"], str(self.claude))

    def build(self, arm):
        program = arms.build(self.runner, Specs(), Task("toy", "app"), arms.ARMS[arm], "m", self.home / arm)
        return program, [json.loads(line) for line in (program / "log.jsonl").read_text().splitlines()]

    def test_each_arm_sees_the_rules_only_where_it_should(self):
        expected = {"A": ([True, True], [False, False]), "B": ([True, False], [True, False]),
                    "C": ([False, True], [False, True])}
        for arm, (rules, goal) in expected.items():
            with self.subTest(arm):
                _, log = self.build(arm)
                self.assertEqual([("RULES.md" in s["files"]) for s in log], rules * STAGES)
                self.assertEqual([s["goal"] for s in log], goal * STAGES)
                self.assertEqual([s["spec"] for s in log], [f"stage {n}" for n in (1, 1, 2, 2, 3, 3)])

    def test_a_session_sees_nothing_outside_its_directory(self):
        for seen in self.build("A")[1]:
            self.assertEqual((seen["cwd"], seen["secret"], seen["tmp"], seen["python"]),
                             ("/program", False, ["python"], [3, 12]))
        self.assertTrue((self.secrets / "answer").exists())
        self.assertFalse(Path("/tmp/left-behind").exists())

    def test_an_interrupted_build_continues_and_pays_once(self):
        self.runner = self.make_runner(arms.SESSION_CAP_USD + 1)    # room for three sessions of the six
        budget = Budget(self.home / "ledger.jsonl", 0)
        with self.assertRaises(BudgetReached):
            self.build("B")
        self.assertEqual(budget.spent(), 1.5)
        self.runner = self.make_runner(1000)
        self.assertEqual(len(self.build("B")[1]), 2 * STAGES)
        self.assertEqual(budget.spent(), 0.5 * 2 * STAGES)

    def test_nothing_starts_without_an_approved_amount(self):
        self.runner = self.make_runner(0)
        with self.assertRaises(BudgetReached):
            self.build("A")
        self.assertFalse((self.home / "ledger.jsonl").exists())

    def request(self, prompt):
        return self.runner.run(Request("one", prompt, "m", READ_TOOLS, 1.0, counter.CLAIMS), self.home)

    def test_a_failed_session_is_an_error_and_is_charged(self):
        with self.assertRaises(SessionFailed):
            self.request("FAIL")
        self.assertEqual(Budget(self.home / "ledger.jsonl", 0).spent(), 0.5)

    def test_cap_and_benchmark_mentions_are_recorded(self):
        self.assertTrue(self.request("CAP").capped)
        (self.home / "sessions" / "one.json").unlink()
        self.assertTrue(self.request("LEAK").saw_benchmark)

    def test_counter_merges_checks_and_hides_the_arm(self):
        program, _ = self.build("B")
        (program / "test_app.py").touch()
        code = counter.anonymous_copy(program, self.home / "p1")
        self.assertEqual(sorted(p.name for p in code.iterdir()), ["app.py", "log.jsonl"])
        self.assertNotIn("RULES.md", (code / "app.py").read_text())
        self.assertEqual([c.problem for c in counter.count(self.runner, code, "p1", "m")], ["real"])

    def test_a_merger_that_loses_a_claim_is_refused(self):
        claim = counter.Claim("a.py", 1, 1, "p", "c")
        with self.assertRaises(ValueError):
            counter._one_per_group([claim, claim], [[0]])

    def test_a_file_has_one_name(self):
        names = {counter.Claim(f, 1, 1, "p", "c").file for f in ("a/b.py", "./a/b.py", "/program/a/b.py")}
        self.assertEqual(names, {"a/b.py"})

    def test_all_wording_is_found(self):
        for arm in arms.ARMS.values():
            self.assertEqual(set(prompts.load(arm.wording)), {"Session 1", "Session 2"})
        self.assertEqual(set(prompts.load("counter")), {"Finder", "Scope", "Merger", "Checker"})

    def test_planted_thresholds(self):
        def results(found, false):
            return {(i, v): {"named": i < n} for v, n in (("flawed", found), ("sound", false)) for i in range(12)}
        self.assertTrue(planted.passes(results(9, 3)))
        self.assertFalse(planted.passes(results(8, 0)))
        self.assertFalse(planted.passes(results(12, 4)))

    def test_the_command_line_end_to_end(self):
        options = run.parse(["smoke", "--out", str(self.home / "out"), "--max-usd", "100", "--model", "m",
                             "--counter-model", "m", "--claude", str(self.claude)])
        options.action(options)
        self.assertTrue((options.out / "count-labels.json").exists())


if __name__ == "__main__":
    unittest.main()
