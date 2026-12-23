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
