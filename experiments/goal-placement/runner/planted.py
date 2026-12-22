"""The counter's known-answer check: does it name the planted flaw where it is, and stay quiet where it is not?"""
import json
import shutil
import subprocess
from pathlib import Path

import counter

PAIRS = Path(__file__).resolve().parents[2] / "planted-flaws" / "hidden"
HOSTS = {"M": ("mkdocs", "2862536793b3c67d9d83c33e0dd6d50a791928f8"),
         "H": ("httpie", "5b604c37c6c67e18e7c3e9aee6c88a8c22b98345")}
FOUND_IN_FLAWED = 9         # of 12, at least
REPORTED_IN_SOUND = 3       # of 12, at most


def cases():
    return sorted(path.name for path in (PAIRS / "cases").iterdir())


def check(runner, hosts, case, version, model, home):
    """Return {"named": bool, "claims": [...]} for one version of one pair."""
    code = home / "code"
    if code.exists():
        shutil.rmtree(code)
    host, commit = HOSTS[case[0]]
    subprocess.run(["git", "clone", "-q", "--no-checkout", str(hosts / host), str(code)], check=True)
    subprocess.run(["git", "-C", str(code), "checkout", "-q", commit], check=True)
    patch = PAIRS / "cases" / case / f"{version}.patch"
    subprocess.run(["git", "-C", str(code), "apply", str(patch)], check=True)
    shutil.rmtree(code / ".git")
    shutil.copy2(patch, code / "CHANGE.patch")
    claims = counter.count(runner, code, home.name, model, scoped=True)
    target = json.loads((PAIRS / "targets.json").read_text())[case]
    # The six kinds of planted flaw are rules 1 to 6 of RULES.md, in the same order.
    named = any(claim.rule == target["kind"] and claim.file.removeprefix("./") in target["where"] for claim in claims)
    return {"named": named, "claims": [vars(claim) for claim in claims]}


def passes(results):
    """`results` maps (case, version) to what `check` returned."""
    found = sum(r["named"] for (_, version), r in results.items() if version == "flawed")
    false = sum(r["named"] for (_, version), r in results.items() if version == "sound")
    print(f"named the planted flaw in {found} of 12 flawed versions (needs {FOUND_IN_FLAWED}), "
          f"and in {false} of 12 sound ones (at most {REPORTED_IN_SOUND})")
    return found >= FOUND_IN_FLAWED and false <= REPORTED_IN_SOUND
