"""The live part of scripts/compare_methods.py, only with fake readers. None of the numbers here is a score of an AI."""

import json
import re
import subprocess

import pytest

from app import ai, core
from app.ai.reader import FakeReader, ReadError
from scripts import compare_methods as cm
from scripts.score_test_set import read
from tests.ai_fakes import answer, guard

PRACTICE = cm.ROOT / "tests" / "data" / "practice_ai.csv"
CASES = read(PRACTICE)


class Clock:
    now = 1_800_000_000.0

    def __call__(self):
        return self.now


def run(folder, reader, cases=CASES, per_day=1000, clock=None):
    return cm.run_live("practice", cases, guard(reader), 60_000, per_day, folder, lambda _s: None, clock or Clock())


def test_the_practice_set():
    assert len(CASES) == 90 and len({case["message"] for case in CASES}) == 90
    for start in range(0, 90, 3):
        three = CASES[start : start + 3]
        assert [case["language"] for case in three] == ["english", "hindi", "hinglish"]
        assert len({(case["level"], case["guide"], case["who"], case["id"][:3]) for case in three}) == 1
    levels = [case["level"] for case in CASES]
    assert all(levels.count(level) >= 15 for level in ("critical", "urgent", "calm"))
    others = {case["message"] for name in ("bob_test_set_A", "unseen_set_B", "unseen_set_C") for case in read(PRACTICE.parent / f"{name}.csv")}
    assert not others & {case["message"] for case in CASES}
    assert not any(re.search(r"\d{6,}|@", case["message"]) for case in CASES)
    text = (PRACTICE.parent / "README.md").read_text(encoding="utf-8")
    assert "Written by an AI, and not a fair final test" in text


def test_the_new_set():
    new = read(PRACTICE.parent / "new_ai_60.csv")
    assert len(new) == 60 and len({case["message"] for case in new}) == 60
    assert all([case["language"] for case in new].count(name) == 20 for name in ("english", "hindi", "hinglish"))
    assert [case["level"] for case in new].count("critical") == 30
    others = {case["message"] for file in PRACTICE.parent.glob("*.csv") if file.name != "new_ai_60.csv" for case in read(file) if "message" in case}
    assert len(others) > 200 and not others & {case["message"] for case in new}


def test_the_first_score_of_the_new_set_is_frozen():
    text = (cm.ROOT / "docs" / "AI_SCORES.md").read_text(encoding="utf-8")
    block = text.split("<!-- new 60: start -->")[1].split("<!-- new 60: end -->")[0]
    for line in ("| Rules | 34 | 6 | 6 of 30 | 20 | 15 of 15 | 41 | 0 |", "| AI | 38 | 0 | 0 of 30 | 20 | 14 of 15 | 46 | 2 |", "| Both | 36 | 0 | 0 of 30 | 24 | 15 of 15 | 44 | 0 |"):
        assert line in block


@pytest.mark.parametrize("pair, p", [((0, 0), 1.0), ((5, 5), 1.0), ((0, 5), 0.0625), ((5, 0), 0.0625), ((1, 9), 0.0215), ((0, 10), 0.00195)])
def test_mcnemar(pair, p):
    assert cm.mcnemar(*pair) == pytest.approx(p, abs=0.0005)


def test_three_ways_on_the_same_messages(tmp_path):
    reader = FakeReader(answer(danger_signs=["fire"], incident_type="medical_emergency"))
    file, why = run(tmp_path, reader)
    assert why == "finished" and len(reader.seen) == 90  # one call for each message, not one for each way
    rows = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines() if line]
    assert set(rows[0]) == {"set", "reader", "commit", "date"} and re.match(r"[0-9a-f]{12}", rows[0]["commit"])
    ways = {way: cm.count([cm.Result(**row[way]) for row in rows[1:]]) for way in cm.WAYS}
    assert ways["ai"]["too low"] == 0
    # The writer of P14 is a child in class 7. No AI may be asked, so the rules must find this one themselves.
    # In the first real run they did not, see docs/AI_SCORES.md.
    assert not [row["id"] for row in rows[1:] if row["both"]["level"] == "too low"]
    assert all(row["rules"]["level"] == "right" for row in rows[1:] if row["id"].startswith("P14"))
    assert ways["ai"]["false alarms"] == 18
    alone = cm.count([cm.judge(case, cm.rules) for case in CASES])
    assert {k: v for k, v in ways["rules"].items() if "ms" not in k} == {k: v for k, v in alone.items() if "ms" not in k}
    text = cm.report_live(file)
    assert all(part in text for part in ("Method: rules", "Method: ai", "Method: both", "| hindi |", "McNemar p = ", "false alarms", "'ok': 90"))


def test_the_file_has_no_message_and_no_label(tmp_path):
    file, _ = run(tmp_path, answer(danger_signs=["snakebite"], guide="snakebite"))
    text = file.read_text(encoding="utf-8") + cm.report_live(file)
    assert not [case["id"] for case in CASES if case["message"] in text]
    assert "snakebite" not in text


def test_unknown_labels_and_broken_answers_are_counted_apart(tmp_path):
    texts = [answer(guide="zebraword"), "{", answer()]
    file, _ = run(tmp_path, FakeReader(lambda _m: texts.pop(0) if len(texts) > 1 else texts[0]))
    text = cm.report_live(file)
    assert "unknown_label 1, bad_answer 1 of" in text
    assert "zebraword" not in file.read_text(encoding="utf-8") + text
    file, _ = run(tmp_path / "good", answer())
    assert "unknown_label 0, bad_answer 0 of" in cm.report_live(file)  # both are always shown


def test_results_can_never_be_committed_by_accident():
    lines = (cm.ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "results/" in lines and not any(line.startswith("!") and "results" in line for line in lines)
    if (cm.ROOT / ".git").exists():
        git = ["git", "-C", str(cm.ROOT)]
        assert subprocess.run([*git, "check-ignore", "-q", "results/live.jsonl"]).returncode == 0
        assert not subprocess.run([*git, "ls-files", "results"], capture_output=True, text=True).stdout


def test_an_ai_that_fails_counts_as_failed_and_both_is_the_rules(tmp_path):
    def broken(_message):
        raise ReadError("blocked")

    file, _ = run(tmp_path, broken)
    rows = [row for row in cm._rows(file) if "id" in row]
    assert all(row["ai"]["failed"] and not row["both"]["failed"] for row in rows)
    assert all(row["both"]["level"] == row["rules"]["level"] for row in rows)


def test_a_run_can_stop_and_go_on(tmp_path):
    class Stop(Exception):
        pass

    reader = FakeReader(answer())
    count = iter(range(100))

    def wait(_seconds):
        if next(count) == 9:
            raise Stop

    with pytest.raises(Stop):
        cm.run_live("practice", CASES, guard(reader), 60, 1000, tmp_path, wait, Clock())
    (file,) = tmp_path.glob("*.jsonl")
    file.write_text(file.read_text(encoding="utf-8") + '{"id": "P05', encoding="utf-8")  # cut off in the middle of a line
    again, why = run(tmp_path, reader)
    assert again == file and why == "finished" and len(reader.seen) == 90
    assert [row["id"] for row in cm._rows(file) if "id" in row] == [case["id"] for case in CASES]


def test_it_stays_under_the_daily_limit_over_all_runs(tmp_path):
    clock, reader = Clock(), FakeReader(answer())
    assert "daily limit" in run(tmp_path, reader, per_day=40, clock=clock)[1] and len(reader.seen) == 40
    assert "daily limit" in run(tmp_path, reader, per_day=40, clock=clock)[1] and len(reader.seen) == 40
    clock.now += cm.DAY + 1
    run(tmp_path, reader, per_day=40, clock=clock)
    assert len(reader.seen) == 80
    clock.now += cm.DAY + 1
    assert run(tmp_path, reader, per_day=40, clock=clock)[1] == "finished" and len(reader.seen) == 90


def test_it_waits_between_two_calls(tmp_path):
    waits = []
    cm.run_live("practice", CASES[:3], guard(answer()), 10, 100, tmp_path, waits.append, Clock())
    assert waits == [6.0] * 3


def test_a_pause_stops_the_run_and_writes_nothing_wrong(tmp_path):
    file, why = run(tmp_path, "{")
    assert "paused" in why and len([row for row in cm._rows(file) if "id" in row]) == 5


def test_without_live_no_ai_is_connected(monkeypatch, capsys):
    monkeypatch.setattr(ai, "connect", lambda settings: pytest.fail("an AI was connected"))
    assert cm.main([str(PRACTICE)]) == 0
    assert "The AI was not asked" in capsys.readouterr().out


def test_live_without_a_key_makes_no_call(capsys):
    assert core.SETTINGS.use_ai is False
    assert cm.main([str(PRACTICE), "--live"]) == 1 and "No call was made" in capsys.readouterr().out

