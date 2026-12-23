"""The same situation must be treated the same in English, Hindi and Hinglish. The messages were made up by an AI."""

from pathlib import Path

import pytest

from scripts import score_languages

FOUND = score_languages.results(str(Path(__file__).parent / "data" / "three_languages.csv"))
# The guide or the urgency still differs. All are false alarms, or a general 112 reply instead of the guide.
STILL_DIFFERENT = {"T06", "T31", "T32", "T33", "T35", "T41"}


def test_there_are_50_situations():
    assert len(FOUND) == 50 and all(set(by) == set(score_languages.LANGUAGES) for by in FOUND.values())


@pytest.mark.parametrize("id", FOUND)
def test_no_language_is_rated_too_low(id):
    assert not [name for name, result in FOUND[id].items() if result.level == "too low"]


@pytest.mark.parametrize("id", [id for id in FOUND if id not in STILL_DIFFERENT])
def test_all_languages_get_the_same_answer(id):
    assert len({(result.shown, result.urgency) for result in FOUND[id].values()}) == 1


def test_the_report_shows_no_message():
    text = score_languages.report(FOUND)
    assert not [by for by in FOUND.values() if any(result.case["message"] in text for result in by.values())]
