"""Prove that the two versions of each case behave the same: both pass the codebase's own test suite, apart from the
tests that fail before any change, and one shared set of tests for the feature.

    python3 check_cases.py WORKDIR [CASE ...]

WORKDIR must hold `mkdocs/` and `httpie/`, clones that contain the pinned commits, and `venv-mkdocs/` and
`venv-httpie/`, Python 3.13 environments with the test requirements of each. Needs only git and the stdlib.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CASES = Path(__file__).parent / "hidden" / "cases"
HOSTS = {
    "M": ("mkdocs", "2862536793b3c67d9d83c33e0dd6d50a791928f8",
          ["-m", "unittest", "discover", "-s", "mkdocs/tests", "-p", "*tests.py", "-t", "."]),
    "H": ("httpie", "5b604c37c6c67e18e7c3e9aee6c88a8c22b98345",
          ["-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"]),
}
FAILS_BEFORE_ANY_CHANGE = {
    "M": {"test_draft_docs_with_comments_from_user_guide"},
    "H": {"test_config_file_inaccessible", "test_terminal_output_request_charset_detection",
          "test_terminal_output_response_charset_detection"},
}


def check(work, case, version):
    host, commit, command = HOSTS[case[0]]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tree = Path(tmp) / "tree"
        git = lambda *args: subprocess.run(["git", *args], check=True, capture_output=True)
        git("clone", "-q", str(work / host), str(tree))
        git("-C", str(tree), "checkout", "-q", commit)
        for patch in (version, "tests"):
            git("-C", str(tree), "apply", str(CASES / case / f"{patch}.patch"))
        run = subprocess.run([str(work / f"venv-{host}" / "bin" / "python"), *command], cwd=tree,
                             env={**os.environ, "PYTHONPATH": str(tree)}, capture_output=True, text=True)
    out = run.stdout + run.stderr
    failed = set(re.findall(r"^(?:FAIL|ERROR): (\w+)", out, re.M))
    failed |= set(re.findall(r"^(?:FAILED|ERROR) \S+?::(\w+)", out, re.M))
    ran = re.search(r"Ran (\d+) tests|(\d+) passed", out)
    unexpected = failed ^ FAILS_BEFORE_ANY_CHANGE[case[0]]
    ok = bool(ran) and not unexpected
    print(f"{case} {version:<7}{'ok' if ok else 'BAD'}  {ran.group(0) if ran else out[-300:]}  {sorted(unexpected) or ''}",
          flush=True)
    return ok


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    cases = sys.argv[2:] or sorted(p.name for p in CASES.iterdir())
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        results = list(pool.map(lambda job: check(work, *job), [(c, v) for c in cases for v in ("sound", "flawed")]))
    sys.exit(not all(results))
