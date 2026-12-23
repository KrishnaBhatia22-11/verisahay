"""A later message completes the first one. Alone, each of them looks harmless or unclear. All messages are made up."""

import pytest

from app import core
from app.schemas import ChatRequest


def talk(*messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    return answer, core.SESSIONS.get(session)


@pytest.mark.parametrize(
    "messages",
    [
        ["i feel sad", "nobody understands", "i bought pills"],
        ["i feel so alone", "i have a rope"],
        ["i am very depressed", "i am standing on the roof"],
        ["main bahut dukhi hu", "mere paas goliyan hain"],
        ["मैं बहुत दुखी हूँ", "मैं छत पर खड़ी हूँ"],
        ["my friend is very sad", "he has a blade"],
        ["i feel hopeless", "i wrote a letter for my family"],
    ],
)
def test_sadness_and_then_a_means_is_self_harm(messages):
    answer, session = talk(*messages)
    assert "self-harm" in session.danger_signs
    assert answer.urgency == "critical" and [c.number for c in answer.contacts][:2] == ["112", "14416"]


@pytest.mark.parametrize("messages", [["i bought pills"], ["i am standing on the roof"], ["my phone is lost", "i bought tablets"]])
def test_without_sadness_it_is_not(messages):
    assert "self-harm" not in talk(*messages)[1].danger_signs


@pytest.mark.parametrize(
    "messages",
    [
        ["she drank phenyl", "by mistake"],
        ["she drank phenyl", "she is 3 years old"],
        ["usne phenyl pi liya", "galti se"],
        ["उसने फिनाइल पी लिया", "वह 3 साल की है"],
    ],
)
def test_poison_and_then_by_mistake_gets_the_poisoning_guide(messages):
    answer, session = talk(*messages)
    assert core._guide(session) == "poisoning" and answer.urgency == "critical"


@pytest.mark.parametrize("messages", [["she drank phenyl", "she wants to die", "by mistake"], ["she drank phenyl", "please help"], ["i drank poison", "my baby is crying"], ["he is sad", "he spilled tea by mistake"]])
def test_no_poisoning_guide_otherwise(messages):
    answer, session = talk(*messages)
    assert answer.steps and core._reply_key("ok", session) != "poisoning"


@pytest.mark.parametrize(
    ("messages", "sign"),
    [
        (["my father fell from the bed", "he is sleepy and vomits"], "shock or collapse"),
        (["accident", "he is sleepy now"], "shock or collapse"),
        (["accident", "his stomach is swollen"], "shock or collapse"),
        (["accident ho gaya", "woh behki baatein kar raha hai"], "shock or collapse"),
        (["my baby has fever", "he is floppy"], "shock or collapse"),
        (["my baby has fever", "he is not drinking"], "shock or collapse"),
        (["my son has loose motions", "his eyes are sunken"], "shock or collapse"),
        (["i am pregnant and unwell", "my head hurts and i see spots"], "shock or collapse"),
        (["बच्चे को बुखार है", "वह दूध नहीं पी रहा"], "shock or collapse"),
        (["snake in my house", "it bit me"], "snakebite"),
        (["ghar mein saanp hai", "usne kaat liya"], "snakebite"),
        (["घर में साँप है", "उसने काट लिया"], "snakebite"),
        (["my uncle comes to my room at night", "i am 11"], "child abuse"),
        (["online friend asked for my photos", "i am 13"], "child abuse"),
        (["i lost my job", "i dont see a point anymore"], "self-harm"),
    ],
)
def test_the_second_message_makes_it_critical(messages, sign):
    answer, session = talk(*messages)
    assert sign in session.danger_signs
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    "messages",
    [
        ["i lost my wallet", "he is sleepy"],
        ["snake in my house", "it is gone"],
        ["my phone is lost", "it bit me"],
        ["i dont see a point in this movie"],
        ["my uncle comes to my house for tea", "i am 11"],
        ["my car has a scratch, nobody is hurt", "i am sleepy"],
    ],
)
def test_the_second_message_alone_is_not(messages):
    assert not talk(*messages)[1].danger_signs
