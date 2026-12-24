"""Stands in for a program under the hidden tests: runs it, and writes down what it was given.

    python recorder.py CASES TEMPORARY PROGRAM...

CASES is where to write, TEMPORARY the folder in which every test has a folder of its own. A test that talks to the program
through a terminal, or whose files are too large, passes through unrecorded.
"""
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

LARGEST = 200_000       # bytes of files around one call


class NotRecorded(Exception):
    """This call cannot be repeated from what can be written down."""


def main():
    cases, temporary, program = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[3:]
    given = program[2:]         # after the interpreter and the program's file
    try:
        root = own_folder(temporary, given)
        files = text_files(root) if root else {}
    except NotRecorded:
        os.execv(program[0], program)
    if sys.stdin is None or sys.stdin.isatty():
        os.execv(program[0], program)
    typed = sys.stdin.read()
    here = str(root or temporary)
    case = {"arguments": [a.replace(here, "{ROOT}") for a in given], "input": typed.replace(here, "{ROOT}"),
            "folder": working_folder(root), "files": {k: v.replace(here, "{ROOT}") for k, v in files.items()}}
    (cases / f"{uuid.uuid4().hex}.json").write_text(json.dumps(case))
    sys.exit(subprocess.run(program, input=typed, text=True).returncode)


def own_folder(temporary, arguments):
    """The test's own folder, or None when the call uses no files."""
    named = [Path(p).resolve() for a in arguments for p in [a.split("=", 1)[-1]] if p.startswith("/")]
    here = Path.cwd().resolve()
    inside = [path for path in [here, *named] if temporary in path.parents]
    root = temporary / inside[0].relative_to(temporary).parts[0] if inside else None
    if any(root not in [path, *path.parents] for path in named):
        raise NotRecorded("the call names a file outside the test's folder")
    return root


def working_folder(root):
    """Where in the test's folder the call was made; its top when it was made elsewhere."""
    here = Path.cwd().resolve()
    return str(here.relative_to(root)) if root in [here, *here.parents] else "."


def text_files(root):
    found, size = {}, 0
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        size += path.stat().st_size
        if size > LARGEST:
            raise NotRecorded("too large")
        try:
            found[str(path.relative_to(root))] = path.read_text()
        except UnicodeDecodeError as error:
            raise NotRecorded(f"{path} is not text") from error
    return found


if __name__ == "__main__":
    main()
