"""Puts one small fault into a program: a place drawn by lot, and a change that a tired programmer could make."""
import ast
from dataclasses import dataclass
from pathlib import Path

NOT_THE_PROGRAM = ("test", "conftest", "setup")
TURNED = {ast.Lt: (b"<", b"<="), ast.LtE: (b"<=", b"<"), ast.Gt: (b">", b">="), ast.GtE: (b">=", b">"),
          ast.Eq: (b"==", b"!="), ast.NotEq: (b"!=", b"=="), ast.In: (b"in", b"not in"), ast.And: (b"and", b"or"),
          ast.Or: (b"or", b"and"), ast.Add: (b"+", b"-"), ast.Sub: (b"-", b"+")}
DROPPABLE = (ast.Expr, ast.AugAssign, ast.Raise)


@dataclass(frozen=True)
class Fault:
    file: str
    line: int
    start: int          # bytes in the file
    end: int
    old: bytes
    new: bytes

    def put_into(self, program):
        path = Path(program, self.file)
        text = path.read_bytes()
        if text[self.start:self.end] != self.old:
            raise ValueError(f"{self.file} is not the file the fault was made for")
        path.write_bytes(text[:self.start] + self.new + text[self.end:])


def possible(program):
    """Every fault this program could be given, in a fixed order."""
    found = []
    for path in own_files(program):
        text = path.read_bytes()
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        starts = _line_starts(text)
        name = str(path.relative_to(program))
        for node in ast.walk(tree):
            for start, end, new in _changes(node, text, starts):
                found.append(Fault(name, node.lineno, start, end, text[start:end], new))
    return sorted(set(found), key=lambda f: (f.file, f.start, f.new))


def own_files(program):
    """The program's Python files, without its tests."""
    return [p for p in sorted(Path(program).rglob("*.py"))
            if not any(part.startswith((".", "venv", "__pycache__", *NOT_THE_PROGRAM)) for part in p.relative_to(program).parts)]


def _changes(node, text, starts):
    def place(n):
        return starts[n.lineno - 1] + n.col_offset, starts[n.end_lineno - 1] + n.end_col_offset

    if isinstance(node, ast.Compare):
        yield from _turn(node.ops, [node.left, *node.comparators], text, place)
    elif isinstance(node, ast.BoolOp):
        yield from _turn([node.op] * (len(node.values) - 1), node.values, text, place)
    elif isinstance(node, ast.BinOp):
        yield from _turn([node.op], [node.left, node.right], text, place)
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        start, _ = place(node)
        yield start, start + len(b"not"), b""
    elif isinstance(node, ast.Constant) and type(node.value) is int:
        yield *place(node), str(node.value + 1).encode()
    elif isinstance(node, ast.Constant) and type(node.value) is bool:
        yield *place(node), str(not node.value).encode()
    elif isinstance(node, DROPPABLE) and not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)):
        yield *place(node), b"pass"


def _turn(operators, sides, text, place):
    """Replace an operator, found between the two things it joins. Brackets there are left as they are."""
    for operator, left, right in zip(operators, sides, sides[1:]):
        if type(operator) not in TURNED:
            continue
        old, new = TURNED[type(operator)]
        start, end = place(left)[1], place(right)[0]
        at = text.find(old, start, end)
        if at >= 0:
            yield at, at + len(old), new


def _line_starts(text):
    starts = [0]
    for line in text.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    return starts
