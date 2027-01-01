"""The script for docs/FAIR_TEST.md. All rows here are fake, written only to test the script. They are no result."""

import csv
import json
import re
from pathlib import Path

import pytest

from scripts import fair_test as tool

NOW, SOON, NONE = tool.LEVELS
ROWS = [
    ["Yes", "fake row, the man is not breathing", "English", NOW, "Illness or injury"],
    ["Yes", "fake row, zzz something terrible that no rule knows", "English", NOW, "Something else"],
    ["Yes", "fake row, when does the library open", "English", NONE, "Something else"],
    ["Yes", "nakli row, mera OTP le liya aur paise gaye", "Hinglish", SOON, "Online fraud"],
]


@pytest.fixture
def write(tmp_path):
    def write_file(rows, name="answers.csv", header=tool.COLUMNS):
        path = tmp_path / name
        with path.open("w", encoding="utf-8", newline="") as file:
            csv.writer(file).writerows([["Timestamp", *header], *(["2027/01/09 10:00:00 am GMT+5:30", *row] for row in rows)])
        return path

    return write_file


def test_it_scores_once_and_keeps_no_text(write, capsys):
    path = write(ROWS)
    assert tool.main(["check", str(path)]) == 0 and tool.main(["score", str(path)]) == 0
    saved = path.with_suffix(".fair_score.json")
    text = saved.read_text(encoding="utf-8")
    found = json.loads(text)
    assert found["messages"] == 4 and found["dangers_found"] == "1 of 2" and found["rows_of_missed_dangers"] == [3]
    assert found["dangers_found_by_language"] == {"English": "1 of 2", "Hindi": "0 of 0", "Hinglish": "0 of 0"}
    assert found["harmless_called_critical"] == "0 of 1" and found["reply_about_the_right_thing"] == "2 of 2"
    for word in ("breathing", "library", "zzz", "10:00", "nakli"):
        assert word not in text + capsys.readouterr().out
    assert tool.main(["score", str(path)]) == 1 and saved.read_text(encoding="utf-8") == text
    assert tool.main(["score", str(write(ROWS[:3], "another_name.csv"))]) == 1  # another name or one row less gives no second chance


@pytest.mark.parametrize("row, words", [
    (["No", *ROWS[0][1:]], "made up"),
    (["Yes", "fake, call me on 9876543210", *ROWS[0][2:]], "personal data"),
    (["Yes", "  ", *ROWS[0][2:]], "no message"),
    (["Yes", "a" * 2001, *ROWS[0][2:]], "longer"),
    (["Yes", "fake", "French", NOW, "Something else"], "not in the form"),
    (ROWS[1], "same as row"),
])
def test_a_row_with_a_problem_stops_the_score(write, capsys, row, words):
    path = write([*ROWS, row])
    assert tool.main(["score", str(path)]) == 1
    said = capsys.readouterr().out
    assert words in said and "row 6" in said and "9876543210" not in said
    assert not path.with_suffix(".fair_score.json").exists()


def test_a_reply_about_nothing_is_not_right_for_self_harm(write):
    path = write([["Yes", f"fake row, {text}", "English", NOW, "Thoughts of hurting oneself"] for text in ("xyzzy blorp flurb", "I want to end my life")])
    assert tool.main(["score", str(path)]) == 0
    assert json.loads(path.with_suffix(".fair_score.json").read_text(encoding="utf-8"))["reply_about_the_right_thing"] == "1 of 2"


def test_a_wrong_file_is_refused(write, tmp_path):
    assert tool.main(["score", str(write(ROWS, header=("a", *tool.COLUMNS[1:])))]) == 1
    assert tool.main(["check", str(write([]))]) == 1 and tool.main(["check", str(tmp_path / "missing.csv")]) == 1
    assert tool.main([]) == tool.main(["score"]) == tool.main(["delete", "x"]) == 2


def test_the_form_and_the_script_have_the_same_words():
    text = (Path(__file__).parent.parent / "docs" / "FAIR_TEST.md").read_text(encoding="utf-8")
    assert tuple(re.findall(r"^\*\*Question \d\*\* \(.*?\): `(.+)`$", text, re.M)) == tool.COLUMNS
    assert re.findall(r"^- `(.+)`$", text, re.M) == [tool.YES, "No", *tool.LANGUAGES, *tool.LEVELS, *tool.KINDS]
    form = text.split("## The form")[1].split("## Score it")[0]
    assert "VeriSahay" not in form and "@" not in form and "112" in form and "14416" in form  # the writers do not see what it is tested with
