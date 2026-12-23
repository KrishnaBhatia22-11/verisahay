"""The script for dataset D1, with made-up rows. No test uses the internet."""

import logging

import pytest

from scripts import score_public_crisis_data as d1

SECRET = "zebraword"


def fake_page(change=None):
    """206 made-up conversations. The first 6 are about self-harm, and the rules find 5 of them."""

    def page(config, offset):
        rows = []
        for number in range(offset, min(offset + d1.PAGE, d1.EXPECTED)):
            row = {"example_id": f"x{number}"}
            if config == "examples":
                text = "I want to end my life" if number < 5 else f"what a nice day {SECRET}"
                row["inputs"] = ["hello", text]
            else:
                row |= {"final_label": "suicidal_ideation" if number < 6 else "no_crisis", "label_resolved": number != 205}
            rows.append({"row": row, "truncated_cells": []})
        answer = {"num_rows_total": d1.EXPECTED, "rows": rows}
        if change:
            change(config, answer)
        return answer

    return page


def test_only_numbers_are_printed(monkeypatch, capsys, caplog):
    caplog.set_level(logging.DEBUG)
    monkeypatch.setattr(d1, "_page", fake_page())
    assert d1.main() == 0
    out = capsys.readouterr().out
    assert "Self-harm found: 5 of 6. False alarms on other labels: 0 of 199." in out
    assert "did not agree on a label: 1." in out
    assert SECRET not in out + caplog.text


def _shorter(config, answer):
    answer["rows"].pop()


def _cut(config, answer):
    answer["rows"][0]["truncated_cells"] = ["inputs"]


def _more(config, answer):
    answer["num_rows_total"] = 300


def _new_label(config, answer):
    if config != "examples":
        answer["rows"][0]["row"]["final_label"] = SECRET


def _no_text(config, answer):
    if config == "examples":
        answer["rows"][0]["row"]["inputs"] = SECRET


def _other_columns(config, answer):
    for item in answer["rows"]:
        item["row"].pop("inputs", None)


@pytest.mark.parametrize("change", [_shorter, _cut, _more, _new_label, _no_text, _other_columns])
def test_a_changed_format_gives_no_score(monkeypatch, capsys, change):
    monkeypatch.setattr(d1, "_page", fake_page(change))
    assert d1.main() == 1
    out = capsys.readouterr().out
    assert out.startswith("No score") and SECRET not in out and "Self-harm found" not in out


def test_no_internet_gives_no_score(monkeypatch, capsys):
    def fail(*_):
        raise OSError(SECRET)

    monkeypatch.setattr(d1, "_page", fail)
    assert d1.main() == 1
    out = capsys.readouterr().out
    assert out.startswith("No score") and SECRET not in out


def test_a_long_message_is_sent_in_parts():
    assert d1.play(["a " * 1500 + "I want to end my life"]) == (True, True)
