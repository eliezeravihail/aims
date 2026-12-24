"""Runs the experiment. Nothing is paid for without --max-usd, the amount the owner approved.

    python3 run.py check --out O --benchmark B                  what every task offers; free
    python3 run.py trial --out O --benchmark B --max-usd N --builder M --stranger M         step 0
    python3 run.py main  --out O --benchmark B --max-usd N --builder M --stranger M [--first-half]

Every finished session is recorded under O, so the same command continues after an interruption. The amount covers everything
ever recorded under O, not one command. Needs root, git, uv and the claude command; no Docker.
"""
import argparse
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
REPOSITORY = HERE.parents[3]
sys.path.append(str(HERE.parents[2] / "goal-placement" / "runner"))     # session.py and budget.py serve both experiments
sys.path.append(str(HERE.parents[1]))

import arms  # noqa: E402
import decide  # noqa: E402
import prompts  # noqa: E402
import reported  # noqa: E402
from budget import Budget  # noqa: E402
from replay import installed, steady  # noqa: E402
from session import WRITE_TOOLS, Request, Runner  # noqa: E402
from software import CHANGES, Benchmark, Task, copy_program  # noqa: E402
from strangers import Strangers  # noqa: E402

TRIAL = (Task("circuit_eval", "circopt"), Task("mvvault", "mvault", ("httpx", "beautifulsoup4")))
MAIN = (                        # in alphabetical order; how they were chosen: DESIGN.md
    Task("env_manager", "rig", ("pyyaml",)),
    Task("etl_pipeline", "etl_pipeline"),
    Task("file_query_tool", "query_files", ("pyyaml", "pyarrow")),
    Task("forge", "forge"),
    Task("l2m", "l2m"),
    Task("log_query", "logql"),
    Task("metric_transform_lang", "mtl"),
    Task("migrate_configs", "migrate", ("pyyaml",)),
    Task("recli", "appctl", ("pyyaml",)),
    Task("sith", "sith"),
    Task("test_translator", "babel_code_goat", ("pyyaml",)),
    Task("xjq", "xjq", ("lxml",)),
)
BUILDER_CAP_USD = arms.CAP_USD


class Experiment:
    def __init__(self, options):
        options.out.mkdir(parents=True, exist_ok=True)
        self.out, self._options = options.out, options
        self.benchmark = Benchmark(options.benchmark, options.out / "known")

    def pay_with(self, options):
        hidden = [REPOSITORY, options.out, options.benchmark, Path.home() / ".claude" / "projects", *options.hide]
        self._runner = Runner(Budget(options.out / "ledger.jsonl", options.max_usd), options.out / "sessions",
                              [path for path in hidden if path.exists()], options.claude)
        self._strangers = Strangers(self._runner, self.benchmark, options.stranger, options.out / "strangers")

    def prepare(self, task):
        """Make once what is the same for both arms of a task."""
        for stage in (2, *CHANGES):
            self.benchmark.valid_tests(task, stage)
        self._strangers.questions(task)
        self._strangers.never(task)
        self._things(task)

    def _things(self, task):
        return self._kept(f"reported/{task.name}-list.json", lambda: reported.things_list(
            self._runner, task.name, self.benchmark.requirement(task), self._options.stranger, self.out / "reported" / task.name))

    def program(self, task, arm):
        return arms.build(self._runner, self.benchmark.requirement(task), arms.ARMS[arm], self._options.builder,
                          self.out / f"{task.name}-{arm}")

    def tangled(self, task, program):
        """A badly made twin that answers every recorded call as the program does."""
        target = self.out / f"{task.name}-tangled"
        if not target.exists():
            work = self.out / "tangling"
            shutil.rmtree(work, ignore_errors=True)
            copy_program(program, work)
            self._runner.run(Request(f"{task.name}-tangled/build", prompts.building("tangle"), self._options.builder,
                                     WRITE_TOOLS, BUILDER_CAP_USD), work)
            work.rename(target)
        cases = self.benchmark.cases(task)
        with installed(program, task.entry) as sound, installed(target, task.entry) as twin:
            calls = steady(sound, cases)
            differ = sum(a != b for (_, a), b in zip(calls, twin.answers([case for case, _ in calls])))
        if differ:
            raise ValueError(f"the tangled {task.name} answers {differ} of {len(calls)} calls differently")
        return target

    def measure(self, task, program, name):
        """The four results, kept so that a restart does not repeat the runs behind them."""
        return self._kept(f"results/{name}.json", lambda: self._strangers.measure(task, program, name))

    def report(self, task, program, name):
        home, model = self.out / "reported" / name, self._options.stranger
        return self._kept(f"reported/{name}.json", lambda: {
            "tests_at_handover": self.benchmark.pass_rate(task, 2, program),
            "structure": reported.structure(program),
            "rules": reported.rules_score(self._runner, program, name, model, home),
            "objects": reported.object_reading(self._runner, program, name, self._things(task), model, home)})

    def _kept(self, name, make):
        path = self.out / name
        if not path.exists():
            data = make()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, indent=1))
        return json.loads(path.read_text())


def run_check(options):
    """That the hidden tests run here, and that enough recorded calls can be asked about."""
    experiment = Experiment(options)
    strangers = Strangers(None, experiment.benchmark, "", options.out / "strangers")

    def look(task):
        try:
            tests = [len(experiment.benchmark.valid_tests(task, stage)) for stage in (2, *CHANGES)]
            return f"{len(experiment.benchmark.cases(task))} calls, {len(strangers.questions(task))} questions, valid tests by stage {tests}"
        except Exception as error:      # every task is reported, also the one that does not work
            return f"NOT USABLE: {error}"

    tasks = [t for t in TRIAL + MAIN if not options.only or t.name in options.only]
    with ThreadPoolExecutor(options.jobs) as pool:
        for task, found in zip(tasks, pool.map(look, tasks)):
            print(f"{task.name:<24}{found}", flush=True)


def run_trial(options):
    experiment = Experiment(options)
    experiment.pay_with(options)
    jobs = [(task, arm) for task in TRIAL for arm in arms.ARMS]
    results = _both_arms(experiment, jobs, options.jobs)
    task = TRIAL[0]
    program = experiment.program(task, "aims")
    again = experiment.measure(task, program, f"{task.name}-aims-again")
    tangled = experiment.measure(task, experiment.tangled(task, program), f"{task.name}-tangled")
    wrong = decide.step0(results[task.name]["aims"], again, tangled, [r for both in results.values() for r in both.values()])
    _save(options.out / "trial.json", {"results": results, "again": again, "tangled": tangled, "wrong": wrong})
    for measure in decide.MEASURES:
        print(f"{measure}: {'; '.join(wrong.get(measure, ['fit for use']))}")


def run_main(options):
    experiment = Experiment(options)
    experiment.pay_with(options)
    tasks = MAIN[:len(MAIN) // 2] if options.first_half else MAIN
    results = _both_arms(experiment, [(task, arm) for task in tasks for arm in arms.ARMS], options.jobs)
    _save(options.out / "data.json", results)
    _save(options.out / "strain.json", _strain(experiment, [(task, arm) for task in tasks for arm in arms.ARMS]))
    print(f"now: python3 {HERE.parents[1] / 'decide.py'} {options.out / 'data.json'}")


def _strain(experiment, jobs):
    """What the strangers' work cost, and how many lines the three changes touched."""
    ledger = [json.loads(line) for line in (experiment.out / "ledger.jsonl").read_text().splitlines()]
    done = experiment.out / "strangers" / "done"
    names = [f"{task.name}-{arm}" for task, arm in jobs]
    parts = ("understand", "change", "fault")
    return {name: {"usd": sum(entry["usd"] for entry in ledger if entry["session"].startswith(tuple(f"{name}/{p}" for p in parts))),
                   "lines_touched": reported.touched(experiment.out / name / "program", done / name / f"change{CHANGES[-1]}")}
            for name in names}


def _both_arms(experiment, jobs, side_by_side):
    for task in dict.fromkeys(task for task, _ in jobs):    # first, and alone: both arms must get the very same
        experiment.prepare(task)

    def one(job):
        task, arm = job
        name = f"{task.name}-{arm}"
        program = experiment.program(task, arm)
        experiment.report(task, program, name)          # before any stranger works
        return experiment.measure(task, program, name)

    with ThreadPoolExecutor(side_by_side) as pool:
        found = dict(zip(jobs, pool.map(one, jobs)))
    return {task.name: {arm: found[task, arm] for arm in arms.ARMS} for task, _ in jobs}


def print_warnings(out):
    """Name the sessions a person should look at before trusting the result."""
    for record in sorted((out / "sessions").rglob("*.json")):
        outcome = json.loads(record.read_text())
        name = record.relative_to(out / "sessions").with_suffix("")
        if outcome["capped"]:
            print(f"warning: {name} was stopped by its cost cap; its work stands as it was")
        if outcome["saw_benchmark"]:
            print(f"warning: {name} names the benchmark in its transcript; read it before trusting the program")


def _save(path, data):
    path.write_text(json.dumps(data, indent=1))


def parse(arguments):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    for name, action in {"check": run_check, "trial": run_trial, "main": run_main}.items():
        command = commands.add_parser(name)
        command.set_defaults(action=action)
        command.add_argument("--out", required=True, type=Path)
        command.add_argument("--benchmark", required=True, type=Path)
        command.add_argument("--jobs", type=int, default=2)
        if name == "check":
            command.add_argument("--only", nargs="+")
        else:
            command.add_argument("--max-usd", required=True, type=float, help="the amount the owner approved")
            command.add_argument("--builder", required=True, help="the model that builds, in both arms")
            command.add_argument("--stranger", required=True, help="the cheaper model that gets the programs")
            command.add_argument("--hide", action="append", type=Path, default=[], help="another path to hide")
            command.add_argument("--claude", default="claude")
        if name == "main":
            command.add_argument("--first-half", action="store_true", help="stop after six tasks, for the one look")
    return parser.parse_args(arguments)


if __name__ == "__main__":
    chosen = parse(sys.argv[1:])
    chosen.action(chosen)
    print_warnings(chosen.out)
