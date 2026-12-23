"""Test set A and its first score. The messages were made up by an AI."""

import hashlib
import re
from pathlib import Path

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
