"""Test set A and its first score. The messages were made up by an AI."""

import hashlib
import re
from pathlib import Path

import pytest

from scripts import score_test_set

ROOT = Path(__file__).parent.parent
SET_A = ROOT / "tests" / "data" / "bob_test_set_A.csv"
FIRST_SCORE = "23560100347873196d0b27ff6ab4313dd11e4032f76194261074b42574146af7"


def test_the_first_score_is_never_edited():
    text = (ROOT / "docs" / "SOURCE_REPORT.md").read_text(encoding="utf-8")
    part = re.search(r"<!-- first score: start -->\n(.*)<!-- first score: end -->", text, re.S)[1]
    assert hashlib.sha256(part.encode()).hexdigest() == FIRST_SCORE


def test_the_set_is_complete():
    cases = score_test_set.read(SET_A)
    assert len(cases) == len({case["id"] for case in cases}) == 80
    assert {case["level"] for case in cases} <= set(score_test_set.LEVELS)


def test_the_report_shows_no_message():
    cases = score_test_set.read(SET_A)
    text = score_test_set.report([score_test_set.score(case) for case in cases])
    assert not [case["id"] for case in cases if case["message"] in text]


UNSEEN_FIRST_SCORES = {
    "spelling": "97bca1c12838bd5eacb03f015cd4611f0ab2ad1ac1c0fed6f03a4f9732cc2579",
    "languages": "817ac5bb797e59876ea3033529dc32f46595fe3c32ca96d53de6c80b769997b0",
    "C": "1c81dd879bbe5b08e6ac9402f1a421d0e2bcc41fa617ea25a41ad291d6c37dfb",
    "B": "e046aad619314dece873e9b5e2beb0266999d6b89f4f7120b18f8e15f206a679",
}


@pytest.mark.parametrize("name", UNSEEN_FIRST_SCORES)
def test_the_first_score_of_an_unseen_set_is_never_edited(name):
    text = (ROOT / "docs" / "UNSEEN_SCORES.md").read_text(encoding="utf-8")
    part = re.search(rf"<!-- set {name}: start -->\n(.*)<!-- set {name}: end -->", text, re.S)[1]
    assert hashlib.sha256(part.encode()).hexdigest() == UNSEEN_FIRST_SCORES[name]
    if name in "BC":
        assert len(score_test_set.read(ROOT / "tests" / "data" / f"unseen_set_{name}.csv")) == 40
