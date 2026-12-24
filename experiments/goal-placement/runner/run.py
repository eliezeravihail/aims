"""Runs the goal-placement experiment. Nothing is paid for without --max-usd, the amount the owner approved.

    python3 run.py tests    --benchmark B                     hidden tests on the reference solutions; free
    python3 run.py smoke    --out O --max-usd N               a tiny program through arm A, and the counter
    python3 run.py planted  --out O --max-usd N --hosts H     step 0, point 1
    python3 run.py trial    --out O --max-usd N --benchmark B --strong M --cheap M     step 0, points 2 and 3
    python3 run.py main     --out O --max-usd N --benchmark B --model M [--first-half]

Every finished session is recorded under --out, so the same command continues after an interruption. The amount covers
everything ever recorded under --out, not one command. H holds clones named `mkdocs` and `httpie`.
"""
import argparse
import json
import random
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import arms
import counter
import planted
from benchmark import MAIN, TRIAL, Benchmark, Task
from budget import Budget
from session import Runner

HERE = Path(__file__).resolve()
REPOSITORY = HERE.parents[3]
REPEATS_WITHIN = 0.25           # two counts of one program may differ by this share of the larger
REPEATS_NEEDED = 3              # of the 4 trial programs
FLAWED = '''"""Prices."""
from decimal import Decimal


def with_tax(price):
    return price * Decimal("1.17")


def invoice_total(prices):
    return sum(price * Decimal("1.17") for price in prices)


def read_price(path):
    try:
        with open(path) as f:
            return Decimal(f.read())
    except Exception:
        return Decimal(-1)
'''                          # breaks rules 1 and 9, so that smoke also reaches the merger and the checker
ROOM = 5                        # mean confirmed violations that leave something to improve


def in_parallel(jobs, work, items):
    with ThreadPoolExecutor(jobs) as pool:
        return list(pool.map(work, items))


def run_tests(options):
    benchmark = Benchmark(options.benchmark)

    def rate(task):
        return benchmark.pass_rate(task, benchmark.reference_solution(task))

    tasks = TRIAL + MAIN
    for task, share in zip(tasks, in_parallel(options.jobs, rate, tasks)):
        print(f"{task.name:<28}{share:.1%}")


def run_smoke(options):
    class Toy:
        def specification(self, task, stage):
            return f"`python {task.entry}.py N` prints N multiplied by {stage + 1}.\n"

    runner = make_runner(options)
    program = arms.build(runner, Toy(), Task("toy", "toy"), arms.ARMS["A"], options.model, options.out / "smoke")
    flawed = options.out / "flawed"
    flawed.mkdir(exist_ok=True)
    (flawed / "shop.py").write_text(FLAWED)
    counts = count_anonymously(runner, options, {"built": program, "flawed": flawed}, rounds=1)
    for name, (claims,) in counts.items():
        print(f"{name}: {len(claims)} confirmed", *(claim.describe() for claim in claims), sep="\n  ")


def run_planted(options):
    runner = make_runner(options)
    jobs = [(case, version) for case in planted.cases() for version in ("sound", "flawed")]
    names = secret_labels(options.out / "planted-labels.json", ["/".join(job) for job in jobs])

    def check(job):
        home = options.out / names["/".join(job)]
        return planted.check(runner, options.hosts, *job, options.counter_model, home)

    results = dict(zip(jobs, in_parallel(options.jobs, check, jobs)))
    save(options.out / "planted.json", {"/".join(job): result for job, result in results.items()})
    print("PASS" if planted.passes(results) else "FAIL: the main run does not happen")


def run_trial(options):
    runner, benchmark = make_runner(options), Benchmark(options.benchmark)
    jobs = [(task, model) for model in (options.strong, options.cheap) for task in TRIAL]

    def build(job):
        task, model = job
        return arms.build(runner, benchmark, task, arms.ARMS["A"], model, options.out / f"trial-{task.name}-{model}")

    programs = dict(zip([f"{task.name}/{model}" for task, model in jobs], in_parallel(options.jobs, build, jobs)))
    counts = {name: [len(claims) for claims in rounds]
              for name, rounds in count_anonymously(runner, options, programs, rounds=2).items()}
    save(options.out / "trial.json", counts)
    repeated = sum(max(pair) - min(pair) <= REPEATS_WITHIN * max(pair) for pair in counts.values())
    print(f"counts: {counts}\nrepeated in {repeated} of 4 (needs {REPEATS_NEEDED})")
    for model in (options.strong, options.cheap):
        found = [n for name, pair in counts.items() if name.endswith(f"/{model}") for n in pair]
        print(f"{model}: {sum(found) / len(found):.1f} violations on average (needs {ROOM})")


def run_main(options):
    runner, benchmark = make_runner(options), Benchmark(options.benchmark)
    tasks = MAIN[:len(MAIN) // 2] if options.first_half else MAIN
    jobs = [(task, arm) for task in tasks for arm in arms.ARMS.values()]

    def build(job):
        task, arm = job
        return arms.build(runner, benchmark, task, arm, options.model, options.out / f"main-{task.name}-{arm.name}")

    built = dict(zip(jobs, in_parallel(options.jobs, build, jobs)))
    programs = {f"{task.name}/{arm.name}": program for (task, arm), program in built.items()}
    counts = count_anonymously(runner, options, programs, rounds=1)
    data = {task.name: {} for task in tasks}
    for (task, arm), program in built.items():
        data[task.name][arm.name] = {"violations": len(counts[f"{task.name}/{arm.name}"][0]),
                                     "tests": benchmark.pass_rate(task, program)}
    save(options.out / "data.json", data)
    print(f"now: python3 {HERE.parent.parent / 'decide.py'} {options.out / 'data.json'}")


def count_anonymously(runner, options, programs, rounds):
    """Count every program under a random label. Returns {program: [confirmed claims of each round]}."""
    jobs = [f"{name}#{number}" for name in programs for number in range(rounds)]
    labels = secret_labels(options.out / "count-labels.json", jobs)

    def count(job):
        code = options.out / labels[job] / "code"
        if code.exists():
            shutil.rmtree(code)
        counter.anonymous_copy(programs[job.split("#")[0]], code)
        return counter.count(runner, code, labels[job], options.counter_model)

    order = sorted(jobs, key=labels.get)
    found = dict(zip(order, in_parallel(options.jobs, count, order)))
    return {name: [found[f"{name}#{number}"] for number in range(rounds)] for name in programs}


def secret_labels(path, names):
    """A random label for each name, written down before anything is counted and reused after a restart."""
    labels = json.loads(path.read_text()) if path.exists() else {}
    for name in names:
        while name not in labels:
            label = f"p{random.SystemRandom().randrange(16 ** 6):06x}"
            if label not in labels.values():
                labels[name] = label
    save(path, labels)
    return labels


def make_runner(options):
    options.out.mkdir(parents=True, exist_ok=True)
    hidden = [REPOSITORY, options.out, Path.home() / ".claude" / "projects", *options.hide]
    hidden += [path for path in (options.benchmark, options.hosts) if path]
    return Runner(Budget(options.out / "ledger.jsonl", options.max_usd), options.out / "sessions",
                  [path for path in hidden if path.exists()], options.claude)


def print_warnings(out):
    """Name the sessions a person should look at before trusting the result."""
    for record in sorted((out / "sessions").rglob("*.json")):
        outcome = json.loads(record.read_text())
        name = record.relative_to(out / "sessions").with_suffix("")
        if outcome["capped"]:
            print(f"warning: {name} was stopped by its cost cap; its work stands as it was")
        if outcome["saw_benchmark"]:
            print(f"warning: {name} names the benchmark in its transcript; read it before trusting the program")


def save(path, data):
    path.write_text(json.dumps(data, indent=1))


def parse(arguments):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.set_defaults(max_usd=0.0, out=None, benchmark=None, hosts=None, hide=[])
    commands = parser.add_subparsers(required=True)
    needs = {"tests": (run_tests, ["benchmark"]), "smoke": (run_smoke, ["model"]), "planted": (run_planted, ["hosts"]),
             "trial": (run_trial, ["benchmark", "strong", "cheap"]), "main": (run_main, ["benchmark", "model"])}
    for name, (action, required) in needs.items():
        command = commands.add_parser(name)
        command.set_defaults(action=action)
        command.add_argument("--jobs", type=int, default=4)
        for option in required:
            command.add_argument(f"--{option}", required=True, type=Path if option in ("benchmark", "hosts") else str)
        if name != "tests":
            command.add_argument("--out", required=True, type=Path)
            command.add_argument("--max-usd", required=True, type=float, help="the amount the owner approved")
            command.add_argument("--counter-model", required=True, help="the same for every count in the experiment")
            command.add_argument("--hide", action="append", type=Path, default=[], help="another path to hide")
            command.add_argument("--claude", default="claude")
        if name == "main":
            command.add_argument("--first-half", action="store_true", help="stop after four programs, for the one look")
    return parser.parse_args(arguments)


if __name__ == "__main__":
    chosen = parse(sys.argv[1:])
    chosen.action(chosen)
    if chosen.out:
        print_warnings(chosen.out)
