"""app/ai/answer.py: only a complete answer with known labels passes."""

import json
from typing import get_args

import pytest

from app import core, rules
from app.ai.answer import LONGEST, MOST_SIGNS, SCHEMA, parse
from app.ai.reader import ReadError
from app.guide_rules import HINTS, NOT_A_GUIDE
from app.labels import GUIDES, SIGNS, Labels
from app.replies import REPLIES
from app.schemas import IncidentType
from tests.ai_fakes import HARMLESS, answer


def test_a_good_answer():
    assert parse(answer()) == Labels()
    full = parse(answer(danger_signs=["fire", "fire", "bleeding"], incident_type="violence", who="witness", is_child="no", guide="burn", unclear=True))
    assert full == Labels(("fire", "bleeding"), "violence", "witness", "no", "burn", True)


@pytest.mark.parametrize("name", HARMLESS)
def test_every_field_is_needed_and_has_one_type(name):
    for wrong in (None, 5, "zebra", ["zebra"], {"a": 1}, [None], [["fire"]]):
        with pytest.raises(ReadError):
            parse(answer(**{name: wrong}))
    with pytest.raises(ReadError):
        parse(json.dumps({key: value for key, value in HARMLESS.items() if key != name}))


@pytest.mark.parametrize(
    "text",
    [
        "", " ", "null", "true", "5", "NaN", "[]", "{}", "{", "not json", answer() + "x", answer() + answer(), "```json\n" + answer() + "\n```",
        "[" * 100_000, " " * LONGEST + answer(), answer(urgency="normal"), answer(reply="Stay calm"), answer(danger_signs=["Fire"]),
        answer(danger_signs=["fire"] * (MOST_SIGNS + 1)), answer(guide="unknown"), answer(guide="diabetes"), answer(guide="choking_child"),
        answer(incident_type="flood"), answer(who="victim"), answer(is_child=True), answer(unclear="false"), answer(unclear=0),
        answer()[:-1] + ', "unclear": true}', None, 5, b"{}", {"danger_signs": []},
    ],
    ids=lambda text: str(text)[:40],
)
def test_everything_else_is_thrown_away(text):
    with pytest.raises(ReadError) as caught:
        parse(text)
    assert str(caught.value) in ("bad_answer", "unknown_label") and caught.value.__context__ is None  # which one: see below


def test_the_schema_has_only_our_own_names():
    fields = SCHEMA["properties"]
    assert set(fields) == {"danger_signs", "incident_type", "who", "is_child", "guide", "unclear"} == set(SCHEMA["required"])
    assert SCHEMA["additionalProperties"] is False
    assert set(fields["danger_signs"]["items"]["enum"]) == set(SIGNS)
    known = {*rules.ALL_SIGNS, rules.HARM_TO_OTHERS, rules.CHILD_ABUSE, rules.POSSIBLE_SELF_HARM, rules.CALL_FOR_HELP, core.NOT_SAFE}
    assert set(SIGNS) == known
    assert set(fields["guide"]["enum"]) == {*GUIDES, "none"} and set(GUIDES) <= set(REPLIES) & set(HINTS) - NOT_A_GUIDE
    assert set(fields["incident_type"]["enum"]) == set(get_args(IncidentType))
    # No urgency, and no place for a sentence.
    for name in ("incident_type", "who", "is_child", "guide"):
        assert fields[name]["type"] == "string" and fields[name]["enum"]


@pytest.mark.parametrize(
    "labels",
    [
        {"danger_signs": ["zebraword"]}, {"danger_signs": ["fire", "zebraword"]}, {"incident_type": "zebraword"}, {"who": "zebraword"},
        {"is_child": "maybe zebraword"}, {"guide": "zebraword"}, {"guide": ""},
    ],
    ids=str,
)
def test_an_unknown_label_has_its_own_code(labels):
    with pytest.raises(ReadError) as caught:
        parse(answer(**labels))
    assert str(caught.value) == "unknown_label" and caught.value.__context__ is None and "zebra" not in repr(caught.value)


@pytest.mark.parametrize(
    "text",
    ["{", "[]", "null", "", answer(urgency="normal"), answer(guide=None), answer(danger_signs="fire"), answer(danger_signs=[1]), answer(unclear="no"),
     answer(danger_signs=["zebraword"], extra=1), answer(danger_signs=["zebraword"] * 11)],
    ids=range(11),
)
def test_a_wrong_shape_is_a_bad_answer_and_not_an_unknown_label(text):
    with pytest.raises(ReadError) as caught:
        parse(text)
    assert str(caught.value) == "bad_answer"
