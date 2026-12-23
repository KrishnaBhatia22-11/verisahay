"""Short, broken messages of a person in a panic. Found in a review, made up by an AI."""

import pytest

from app import rules
from tests.test_later_messages import talk


@pytest.mark.parametrize(
    "message, sign",
    [
        ("he fell from the roof", "serious injury"), ("my son fell from the second floor", "serious injury"), ("she fell off a ladder", "serious injury"),
        ("papa chhat se gir gaye", "serious injury"), ("gir gaya chhat se", "serious injury"), ("बच्चा छत से गिर गया", "serious injury"),
        ("hes blue", "not breathing"), ("the baby is all blue", "not breathing"),
        ("someone is in my house", "break-in"), ("there is someone in my house right now", "break-in"), ("ghar mein koi ajnabi hai", "break-in"),
        ("घर में कोई छिपा है", "break-in"),
    ],
)
def test_short_messages_are_critical(message, sign):
    assert sign in rules.danger_signs(message)
    answer = talk(message)
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    "message",
    [
        "my phone fell from the balcony", "mera phone chhat se gir gaya", "a leaf fell from the tree", "ped se aam gir gaya", "फोन छत से गिर गया",
        "he has a blue shirt", "she is wearing blue", "the sky is blue", "someone in my house has a cold", "someone in our house needs a job",
        "ghar mein koi nahi hai", "prices fell from last year",
    ],
)
def test_similar_messages_are_not(message):
    assert rules.danger_signs(message) == []


@pytest.mark.parametrize(
    "message, incident",
    [
        ("my mom fell and hit her head", "medical_emergency"), ("she hit her head", "medical_emergency"), ("my son hit his head on the table", "medical_emergency"),
        ("he slipped in the bathroom and hit his head", "medical_emergency"), ("the baby fell and bumped her head", "medical_emergency"),
        ("he hit her head", "violence"), ("he hit her in the face", "violence"), ("she fell because he hit her", "violence"),
        ("she fell and he hit her head", "violence"), ("my husband hit her head", "violence"), ("they hit his head with a stick", "violence"),
        ("a man hit her head", "violence"), ("a man hit his head with a rod", "violence"),
    ],
)
def test_a_bump_is_not_an_attack(message, incident):
    found = talk(message).incident_type
    assert found == incident or (incident, found) == ("violence", "domestic_violence")


def test_the_whole_story_in_small_pieces():
    answer = talk("my mom", "she fell", "hit her head", "she is sleepy")
    assert answer.incident_type == "medical_emergency" and answer.urgency == "critical"
    assert "112" in answer.steps[0].text


@pytest.mark.parametrize("message", ["heat stroke, he is confused", "he has sunstroke", "usko loo lag gayi hai", "दादा को लू लग गई है"])
def test_a_heat_stroke_is_critical_but_not_a_stroke(message):
    answer = talk(message)
    assert answer.urgency == "critical" and "112" in answer.steps[0].text
    assert "stroke" not in rules.danger_signs(message)
    assert answer.steps[1:] == talk("he is unconscious" if message.isascii() and "loo" not in message else {"usko loo lag gayi hai": "woh behosh hai"}.get(message, "वह बेहोश है")).steps[1:]


def test_heat_stroke_and_a_stroke_together_keep_both():
    assert {"stroke", "shock or collapse"} <= set(rules.danger_signs("heat stroke, and now his face is drooping"))


@pytest.mark.parametrize("message", ["I cut my wrist by accident", "he drank cleaner by accident", "I burned my hand by accident"])
def test_by_accident_is_not_a_road_accident(message):
    assert talk(message).incident_type == "medical_emergency"


@pytest.mark.parametrize("message", ["I saw a road accident", "he was injured in an accident", "a car hit him by accident", "I hit a man with my car by accident", "I hit someone by accident while driving"])
def test_a_road_accident_stays_one(message):
    assert talk(message).incident_type == "road_accident"
