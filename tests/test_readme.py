"""README.md must fit the project: every file, script, link and number in it."""

import importlib.util
import re
from pathlib import Path

import pytest

from scripts.break_on_purpose import CHANGES

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_every_app_file_is_explained():
    files = {file.name for file in (ROOT / "app").glob("*.py")} - {"__init__.py"}
    assert files == {Path(name).name for name in re.findall(r"`((?:app/)?[a-z_]+\.py)`", README)}


@pytest.mark.parametrize("name", sorted(set(re.findall(r"scripts\.[a-z_]+", README))))
def test_every_script_exists(name):
    assert importlib.util.find_spec(name)


def test_every_script_is_explained():
    assert {f"scripts.{file.stem}" for file in (ROOT / "scripts").glob("*.py")} <= set(re.findall(r"scripts\.[a-z_]+", README))


@pytest.mark.parametrize("file", sorted({*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")}), ids=lambda file: file.name)
def test_every_link_to_a_file_works(file):
    links = re.findall(r"\]\((?!https?://|#)([^)#\s]+)", file.read_text(encoding="utf-8"))
    assert not [link for link in links if not (file.parent / link).exists()]


def test_the_number_of_deliberate_mistakes():
    assert f"in {len(CHANGES)} ways" in README and f"{len(CHANGES)} deliberate mistakes" in README


def test_the_commands_use_files_that_exist():
    commands = re.search(r"```powershell\n(.*?)```", README, re.S)[1]
    assert "requirements-dev.txt" in commands and (ROOT / "requirements-dev.txt").exists()
    from app.main import app

    assert "app.main:app" in commands and app.title
