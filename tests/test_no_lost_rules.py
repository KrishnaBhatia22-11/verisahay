"""Python keeps only the last of two equal keys, so a rule or a test could disappear without an error."""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
FILES = [file for folder in ("app", "scripts", "tests") for file in sorted((ROOT / folder).glob("*.py"))]


def repeated(names):
    return sorted({name for name in names if names.count(name) > 1})


@pytest.mark.parametrize("file", FILES, ids=lambda file: f"{file.parent.name}/{file.name}")
def test_nothing_is_defined_twice(file):
    tree = ast.parse(file.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            assert not repeated([key.value for key in node.keys if isinstance(key, ast.Constant)]), node.lineno
    assert not repeated([node.name for node in tree.body if isinstance(node, ast.FunctionDef | ast.ClassDef)])
    # A second "_NAME = ..." further down replaces the first one for every function above it.
    targets = [target for node in tree.body if isinstance(node, ast.Assign) for target in node.targets]
    assert not repeated([target.id for target in targets if isinstance(target, ast.Name) and target.id.isupper()])


def test_a_gap_has_one_digit():
    """In a rule, "~9" means up to nine words. "~12" would mean one word and then the figure 2."""
    import re

    for file in sorted((ROOT / "app").glob("*.py")):
        assert not re.search(r"~\d\d", file.read_text(encoding="utf-8")), file.name
