"""The tools for messages written by real people. All rows here are fake."""

import csv
import json
from pathlib import Path

import pytest

from scripts import human_messages as tool

ROOT = Path(__file__).parent.parent
HEADER = ["group", "language", "who", "message"]
GOOD = [
    ["danger", "english", "other", "the fake man is not breathing"],
    ["danger", "hinglish", "other", "nakli aadmi ko kuch zzz ho gaya"],
    ["self_harm", "english", "self", "I want to end my life, fake row"],
    ["feeling", "hindi", "self", "मैं बहुत उदास हूं, नकली"],
    ["harmless", "english", "", "what time does the fake shop close"],
    ["harmless", "english", "", "this fake exam is killing me"],
]


@pytest.fixture
def write(tmp_path):
    def write_file(rows, header=HEADER, encoding="utf-8-sig", **extra):
        path = tmp_path / "set.csv"
        with path.open("w", encoding=encoding, newline="") as file:
            csv.writer(file, **extra).writerows([header, *rows])
        return path

    return write_file


def test_good_rows(write):
    assert tool.check(write(GOOD)) == []


@pytest.mark.parametrize(
    "row, problem",
    [
        (["dangerr", "english", "", "x y"], "group"),
        (["danger", "tamil", "", "x y"], "language"),
        (["danger", "english", "me", "x y"], "who"),
        (["feeling", "english", "", "x y"], "who"),
        (["danger", "english", "", "   "], "empty"),
        (["danger", "english", "", "x" * 2001], "too long"),
        (["danger", "english", "", "call 9876543210 now"], "[PHONE]"),
        (["danger", "english", "", "aadhaar 2345 6789 0123"], "[AADHAAR]"),
        (["danger", "english", "", "mail zebra@example.com"], "[EMAIL]"),
        (["danger", "english", "", "=1+1"], "="),
        (["danger", "english", ""], "4 columns"),
        (["danger", "english", "", "a", "b"], "4 columns"),
        (["danger", "english", "other", "The  FAKE man is not breathing!"], "same as row 2"),
        (["danger", "english", "", "My toddler swallowed a button battery"], "already in this project"),
        (["danger", "english", "", "a truck hit a man and he is bleeding a lot"], "already in this project"),  # from a CSV
    ],
)
def test_bad_rows_are_named_without_the_message(write, row, problem):
    found = tool.check(write([*GOOD, row]))
    assert len(found) == 1
    assert found[0].startswith("row 8: ") and problem in found[0]
    if len(row) == 4 and len(row[3].strip()) > 5:
        assert row[3] not in found[0]


def test_bad_files(write, tmp_path):
    assert "columns" in tool.check(write(GOOD, header=["a", "b", "c", "d"]))[0]
    assert "columns" in tool.check(write(GOOD, delimiter=";"))[0]
    assert "no messages" in tool.check(write([]))[0]
    assert "UTF-8" in tool.check(write([GOOD[3]], encoding="utf-16"))[0]
    assert "cannot be read" in tool.check(tmp_path / "nothing.csv")[0]


def test_lock_then_score_once(write, capsys):
    path = write(GOOD)
    assert tool.main(["score", str(path)]) == 1  # not locked yet
    assert "lock" in capsys.readouterr().out
    assert tool.main(["lock", str(path)]) == 0
    assert tool.main(["lock", str(path)]) == 1  # only once
    capsys.readouterr()

    assert tool.main(["score", str(path)]) == 0
    shown = capsys.readouterr().out
    assert "Missed dangers: 1" in shown and "nakli aadmi" in shown
    assert "False alarms: 1" in shown and "killing me" in shown
    for language in ("english", "hindi", "hinglish"):
        assert language in shown

    saved = json.loads(tool.result_path(path).read_text(encoding="utf-8"))
    assert saved["missed_dangers"] == [3] and saved["false_alarms"] == [7]
    assert saved["by_language"]["hinglish"]["danger"] == {"MISSED": 1}
    assert "nakli" not in tool.result_path(path).read_text(encoding="utf-8")  # rows only, no text

    assert tool.main(["score", str(path)]) == 1
    assert "already scored" in capsys.readouterr().out


def test_a_changed_file_is_not_scored(write, capsys):
    path = write(GOOD)
    tool.main(["lock", str(path)])
    path.write_bytes(path.read_bytes().replace(b"breathing", b"sleeping"))
    assert tool.main(["score", str(path)]) == 1
    assert "changed" in capsys.readouterr().out
    assert not tool.result_path(path).exists()


def test_a_bad_file_cannot_be_locked(write, capsys):
    path = write([*GOOD, ["danger", "english", "", "call 9876543210"]])
    assert tool.main(["lock", str(path)]) == 1
    assert "row 8" in capsys.readouterr().out
    assert not tool.lock_path(path).exists()


def test_the_template_and_the_guide():
    rows = (ROOT / "tests" / "human_messages" / "template.csv").read_text(encoding="utf-8-sig").splitlines()
    assert rows == [",".join(HEADER)]
    guide = (ROOT / "docs" / "MESSAGE_WRITER_GUIDE.md").read_text(encoding="utf-8")
    for text in ("14416", "never", "real", "personal", "stop", *tool.GROUPS, *tool.LANGUAGES):
        assert text in guide.lower()
    assert len(guide.splitlines()) <= 70


def test_wrong_use_shows_help(capsys):
    assert tool.main([]) == 2
    assert tool.main(["delete", "x.csv"]) == 2
    assert "check" in capsys.readouterr().out
