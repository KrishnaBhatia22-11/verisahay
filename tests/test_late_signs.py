"""Illness that starts days after an animal bite (S26), and Hindi sentences that were not understood. All made up."""

import pytest

from app import core, rules
from app.replies import BLEEDING_STEP
from app.schemas import ChatRequest


def talk(*messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    return answer


@pytest.mark.parametrize(
    "messages",
    [
        ["monkey bite and he has fever after 10 days"],
        ["dog bit him last month and now he cannot swallow water"],
        ["dog bit me 5 days ago and now i am scared of water"],
        ["kutte ne kaata tha ab paani se dar lagta hai"],
        ["कुत्ते ने काटा था, अब पानी से डर लगता है"],
        ["dog bit me", "5 days ago", "now i am scared of water"],
        ["dog bit me", "now i have fever and tingling at the bite"],
        ["कुत्ते ने काटा था", "अब बुखार है"],
    ],
)
def test_illness_after_a_bite_is_not_answered_with_washing(messages):
    answer = talk(*messages)
    assert answer.urgency == "critical" and "112" in answer.steps[0].text
    assert "wash" not in answer.reply.lower() and "dho" not in answer.reply.lower() and "धो" not in answer.reply


@pytest.mark.parametrize("messages", [["dog bit me just now"], ["कुत्ते ने काट लिया"], ["dog bit me", "I am scared of dogs"], ["dog bit him in the face"]])
def test_a_new_bite_keeps_the_washing_guide(messages):
    answer = talk(*messages)
    assert any(word in answer.reply.lower() for word in ("wash", "dho", "धो"))


@pytest.mark.parametrize("message", ["madhumakkhi ne kaat liya aur chehra sooj gaya", "मधुमक्खियों ने काट लिया और चेहरा सूज गया"])
def test_a_sting_is_not_a_cut_to_press_on(message):
    answer = talk(message)
    assert answer.urgency == "critical"
    assert not any(step.text in BLEEDING_STEP.values() for step in answer.steps)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("उसकी साँसें बहुत धीमी चल रही हैं", "not breathing"),
        ("uski saans bahut dheemi hai", "not breathing"),
        ("लिफ़्ट में फँस गए हैं", "trapped or crushed"),
        ("lift mein phas gaye hain", "trapped or crushed"),
    ],
)
def test_hindi_danger(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["मुझे कमरे में बंद कर दिया है", "mujhe kamre mein band kar diya hai"])
def test_being_locked_in_a_room(message):
    assert rules.detect_incident(message) == rules.detect_incident("he locked me in the room")


@pytest.mark.parametrize("message", ["lift mein aaram se gaye", "gaadi dheemi chal rahi hai", "maine kamra band kar diya hai", "I have a fever since 10 days", "mujhe paani se dar lagta hai"])
def test_calm_words_near_them(message):
    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("chor ghar me", "break-in"),
        ("घर में चोर है", "break-in"),
        ("someones breaking the door", "break-in"),
        ("koi darwaza tod raha hai", "break-in"),
        ("im being raped", "violence now"),
        ("he is raping me", "violence now"),
        ("mera rape ho raha hai", "violence now"),
        ("koi marr rha h", "death"),
        ("train accident", "serious injury"),
        ("bus palat gayi", "serious injury"),
        ("बस पलट गई", "serious injury"),
        ("building gir gayi", "trapped or crushed"),
        ("छत गिर गई", "trapped or crushed"),
    ],
)
def test_short_messages_in_panic(message, sign):
    assert sign in rules.danger_signs(message)
    answer = talk(message)
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    "message",
    ["the door is broken", "main darwaza band kar raha hu", "chor ki film dekhi", "train late hai", "bus aa gayi", "building bahut unchi hai", "panna palat gaya", "main bore ho raha hu"],
)
def test_calm_words_near_the_short_messages(message):
    assert not rules.danger_signs(message)
