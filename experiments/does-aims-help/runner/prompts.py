"""The wording of every session, one file each in `prompts/`."""
from pathlib import Path

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def load(name):
    return (PROMPTS / f"{name}.md").read_text().strip()


def building(name):
    """The wording for a session that writes code."""
    return f"{load('common')}\n\n{load(name)}"
