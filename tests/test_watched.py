"""A victim whose phone is watched, or who writes while the attacker is near. Found in a review, made up by an AI."""

import pytest

from app import rules
from tests.test_later_messages import talk

AFRAID = [
    "i am scared of my husband", "I am afraid of my father in law", "mujhe apne pati se dar lagta hai", "मुझे पति से डर लगता है",
    "he reads my messages", "my husband is always checking my phone", "he is tracking my location",
]


@pytest.mark.parametrize("message", AFRAID)
def test_fear_at_home_gets_the_helplines_and_the_discreet_mode(message):
    answer = talk(message)
    assert answer.incident_type == "domestic_violence" and answer.discreet_mode
    assert "181" in [contact.number for contact in answer.contacts]


@pytest.mark.parametrize("message", ["my father in law touches me", "he locked me in", "he burned my hand with a cigarette", "she locks me in the room"])
def test_it_is_violence(message):
    answer = talk(message)
    assert answer.incident_type in ("violence", "domestic_violence")
    assert "181" in [contact.number for contact in answer.contacts]


@pytest.mark.parametrize("first", ["my husband hits me", "a man beat me", "पति मुझे मारता है"])
@pytest.mark.parametrize("then", ["he is coming", "he is here now", "hes back", "I have to hide", "wo aa raha hai", "woh ghar par hai", "वह आ रहा है", "main chhip rahi hoon"])
def test_the_attacker_is_near(first, then):
    answer = talk(first, then)
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize("then", ["he is not here", "he is at work", "the police are coming", "ok thanks", "he is not home"])
def test_no_new_danger(then):
    assert talk("my husband hits me", then).urgency == "urgent"


@pytest.mark.parametrize(
    "message",
    ["he is coming", "my husband is home now", "he is here", "I am scared of my father's health", "I am scared of the exam", "this song touches me", "I checked my phone",
     "the watch on my phone is slow", "I locked my car", "I burned my hand", "mujhe chhipkali se dar lagta hai"],
)
def test_without_violence_before_it_is_an_everyday_message(message):
    assert rules.danger_signs(message) == [] and rules.detect_incident(message) not in ("violence", "domestic_violence")


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("he put a tracker on my phone", "domestic_violence"),
        ("वह मुझे घर से निकलने नहीं देता", "domestic_violence"),
        ("woh mujhe ghar se nikalne nahi deta", "domestic_violence"),
        ("usne mere saath zabardasti ki", "violence"),
        ("उसने मेरे साथ ज़बरदस्ती की", "violence"),
    ],
)
def test_control_and_force_get_the_right_help(message, incident):
    from app import core
    from app.schemas import ChatRequest

    answer = core.chat(ChatRequest(message=message))
    assert answer.incident_type == incident
    assert "181" in [contact.number for contact in answer.contacts]


@pytest.mark.parametrize(
    ("first", "age"),
    [
        ("my dad hits me", "i am 14"),
        ("my dad hits me", "I am only 13 please help"),
        ("my uncle touches me", "i am 11 years old"),
        ("my stepfather comes into my room at night", "i am 13"),
        ("papa mujhe marte hain", "main 12 saal ki hu"),
        ("पापा मुझे मारते हैं", "मैं 12 साल की हूं"),
    ],
)
def test_a_child_who_gives_the_age_later(first, age):
    from app import core
    from app.schemas import ChatRequest

    session = core.chat(ChatRequest(message=first)).session_id
    answer = core.chat(ChatRequest(message=age, session_id=session))
    assert answer.urgency == "critical"
    assert [contact.number for contact in answer.contacts][:2] == ["112", "1098"]


@pytest.mark.parametrize("later", ["i am 34", "i am 5 months pregnant", "i am 10 minutes away", "i am 2 streets away", "main 30 saal ki hu"])
def test_other_numbers_are_not_the_age_of_a_child(later):
    from app import core
    from app.schemas import ChatRequest

    session = core.chat(ChatRequest(message="my husband hits me")).session_id
    answer = core.chat(ChatRequest(message=later, session_id=session))
    assert "1098" not in [contact.number for contact in answer.contacts][:2]


def test_an_age_alone_is_not_child_abuse():
    from app import rules

    assert not rules.danger_signs("i am 14")


@pytest.mark.parametrize("message", ["my dad hits me i am 14 near the market", "I am 12 he beats me daily", "my uncle touches me I am 9 and scared"])
def test_any_word_may_follow_the_age(message):
    from app import rules

    assert "child abuse" in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["he hits me I am 5 months pregnant", "he hit me I am 10 minutes away", "she beats me I am 5 feet tall", "he hits me I am 15 km from home"])
def test_a_unit_after_the_number_is_no_age(message):
    from app import rules

    assert "child abuse" not in rules.danger_signs(message)
