"""Runs one model session in a directory it cannot see out of, and records what it did and cost."""
import json
import re
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path

PROGRAM_DIR = Path("/program")      # every session sees its directory here, so no path tells it which arm it is
SCRATCH = Path("/tmp")              # empty for every session, so that none reads what another left there
PYTHON = "3.12"
EFFORT = "medium"                   # stated, so that it is not inherited from whoever starts the runner
TIMEOUT_SECONDS = 2 * 60 * 60
WRITE_TOOLS = ("Bash", "Read", "Write", "Edit", "Glob", "Grep")
READ_TOOLS = ("Read", "Glob", "Grep")
GIVEAWAY = re.compile(r"slop-?code|scb-problems|scbench", re.I)


class SessionFailed(Exception):
    """The session did not finish; its work must not be used."""


@dataclass(frozen=True)
class Request:
    name: str
    prompt: str
    model: str
    tools: tuple
    cap_usd: float
    schema: dict | None = None      # shape of a structured answer, when one is wanted


@dataclass(frozen=True)
class Outcome:
    answer: dict | None
    usd: float
    capped: bool                    # stopped by its own cost cap; its work stands as it is
    saw_benchmark: bool             # the transcript names the benchmark: read it before trusting the run


class Runner:
    """Knows how to start a session: the command, what it hides, where records go, and the spending limit."""

    def __init__(self, budget, records, hidden, claude="claude"):
        self._budget = budget
        self._records = records
        self._hidden = _outermost([Path(p).resolve() for p in hidden] + [SCRATCH])
        self._claude = claude

    def run(self, request, directory):
        """Run the session, or return the recorded outcome if it already finished."""
        record = self._records / f"{request.name}.json"
        if record.exists():
            return Outcome(**json.loads(record.read_text()))
        record.parent.mkdir(parents=True, exist_ok=True)
        self._budget.reserve(request.cap_usd)
        cost = request.cap_usd      # what is charged if the real cost never becomes known
        try:
            transcript = self._execute(request, directory)
            record.with_suffix(".jsonl").write_text(transcript)
            result = _final_event(transcript, request.name)
            cost = result["total_cost_usd"]
        finally:
            self._budget.settle(request.cap_usd, cost, request.name)
        outcome = _outcome(result, transcript, request)
        record.write_text(json.dumps(vars(outcome)))
        return outcome

    def _execute(self, request, directory):
        PROGRAM_DIR.mkdir(exist_ok=True)
        command = [self._claude, "-p", "--safe-mode", "--strict-mcp-config", "--no-session-persistence",
                   "--output-format", "stream-json", "--verbose", "--model", request.model, "--effort", EFFORT,
                   "--max-budget-usd", str(request.cap_usd), "--permission-mode", "acceptEdits",
                   "--tools", ",".join(request.tools), "--allowedTools", ",".join(request.tools)]
        if request.schema:
            command += ["--json-schema", json.dumps(request.schema)]
        # The mounts exist only inside this one process tree. The program is mounted before its parents are hidden.
        steps = [f"mount --bind {shlex.quote(str(directory.resolve()))} {PROGRAM_DIR}"]
        steps += [f"mount -t tmpfs none {shlex.quote(str(path))}" for path in self._hidden]
        environment = SCRATCH / "python"        # new and empty for each session
        steps += [f"uv venv -q --seed --python {PYTHON} {environment}", f"export PATH={environment}/bin:$PATH"]
        steps += [f"cd {PROGRAM_DIR}", f"exec {shlex.join(command)}"]
        try:
            done = subprocess.run(["unshare", "-m", "sh", "-c", " && ".join(steps)], input=request.prompt,
                                  capture_output=True, text=True, timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired as late:
            raise SessionFailed(f"{request.name}: no answer after {TIMEOUT_SECONDS} seconds") from late
        if not done.stdout.strip():
            raise SessionFailed(f"{request.name}: exit {done.returncode}: {done.stderr[-500:]}")
        return done.stdout


def _outermost(paths):
    """Drop paths inside another one: hiding the outer path hides them, and they could not be mounted after it."""
    return sorted({p for p in paths if not any(other in p.parents for other in paths)})


def _final_event(transcript, name):
    for line in reversed(transcript.splitlines()):
        event = json.loads(line)
        if event.get("type") == "result":
            return event
    raise SessionFailed(f"{name}: the transcript has no result")


def _outcome(result, transcript, request):
    capped = result.get("subtype") == "error_max_budget_usd"
    answer = result.get("structured_output")
    if result.get("is_error") and not capped:
        raise SessionFailed(f"{request.name}: {result.get('subtype')}: {str(result.get('result'))[:500]}")
    if request.schema and answer is None:
        raise SessionFailed(f"{request.name}: no structured answer")
    return Outcome(answer, result["total_cost_usd"], capped, bool(GIVEAWAY.search(transcript)))
