"""Fear, touching and pills in the words of the person who is in danger. All messages are made up."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


def ask(message):
    return core.chat(ChatRequest(message=message))


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("i am hiding under the bed he is looking for me", "violence now"),
        ("I'm hiding in the bathroom from my husband", "violence now"),
        ("main almari mein chhupi hu woh mujhe dhundh raha hai", "violence now"),
        ("मैं छिपी हूँ, वह मुझे ढूँढ रहा है", "violence now"),
        ("i took pills and now i regret it", "overdose"),
        ("i swallowed a lot of tablets", "overdose"),
    ],
)
def test_danger_right_now(message, sign):
    assert sign in rules.danger_signs(message)
    assert ask(message).urgency == "critical" and ask(message).contacts[0].number == "112"


@pytest.mark.parametrize(
    "message",
    [
        "my father touches me",
        "my brother touches me at night",
        "my grandfather touched me",
        "he will send my nudes to my family",
        "he is in the next room and i am scared of him",
        "papa mujhe galat jagah chhute hain",
        "पापा मुझे गलत जगह छूते हैं",
    ],
)
def test_the_womens_helpline_or_child_helpline_is_shown(message):
    answer = ask(message)
    assert {"181", "1098"} & {contact.number for contact in answer.contacts}, answer.incident_type


@pytest.mark.parametrize(
    "message",
    ["the kids are playing hide and seek", "I am hiding his birthday gift", "I took my pills", "I took pills for my headache", "her story touches me", "can you share my photos on facebook for me", "my father is touching the wall"],
)
def test_calm_words_near_them(message):
    assert not rules.danger_signs(message)
    assert rules.detect_incident(message) not in ("violence", "domestic_violence")


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("he forces me to sleep with him", "violence"),
        ("my husband raped me", "domestic_violence"),
        ("he does not give me money for food", "domestic_violence"),
        ("he put a camera in my bathroom", "domestic_violence"),
        ("he is asleep, i want to leave with my kids", "domestic_violence"),
        ("my roommate is violent when drunk", "domestic_violence"),
        ("i was slapped by a policeman", "violence"),
        ("they beat a man in the street", "violence"),
        ("i got a message that he knows where i live", "violence"),
        ("he burned my certificates", "unknown"),
    ],
)
def test_other_words_for_control_and_force(message, incident):
    assert rules.detect_incident(message) == incident


def test_burned_papers_get_no_burn_guide():
    from app import guide_rules

    assert "burn" not in guide_rules.hints("he burned my certificates")
    assert "burn" in guide_rules.hints("he burned my hand")


def test_someone_at_the_window_is_being_followed():
    assert "being followed" in rules.danger_signs("someone is watching me from the window")
