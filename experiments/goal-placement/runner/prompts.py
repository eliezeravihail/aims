"""Reads the frozen wording from `prompts/*.md`: each bold heading names the quoted text below it."""
import re
from pathlib import Path

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def load(name):
    """Return {heading: text} for one prompt file."""
    texts, heading = {}, None
    for line in (PROMPTS / f"{name}.md").read_text().splitlines():
        if found := re.match(r"\*\*(.+?)\*\*", line):
            heading = found.group(1)
            texts[heading] = []
        elif line.startswith(">"):
            if heading is None:
                raise ValueError(f"{name}.md: quoted text before any heading")
            texts[heading].append(line[1:].strip())
    return {heading: " ".join(lines) for heading, lines in texts.items() if lines}
