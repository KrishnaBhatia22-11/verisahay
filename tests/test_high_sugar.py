"""High blood sugar must never get the guide that gives sugar. All messages are made up.

Source: https://www.nhs.uk/conditions/high-blood-sugar-hyperglycaemia/ (drowsy or confused with high sugar is an emergency)
"""

import pytest

from app import core, rules
from app.schemas import ChatRequest

GIVES_SUGAR = ("teaspoons of sugar", "chammach cheeni", "चम्मच चीनी")


def talk(*messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    return answer


def gives_sugar(answer):
    text = " ".join([answer.reply, *(step.text for step in answer.steps)])
    return any(words in text for words in GIVES_SUGAR) or "sugar now" in text


@pytest.mark.parametrize(
    "messages",
    [
        ["my diabetic dad has sugar 500 and is confused"],
        ["my diabetic mother has very high sugar and is drowsy"],
        ["papa ko sugar hai, sugar 450 hai aur behki baatein kar rahe hain"],
        ["पापा को शुगर है, शुगर बहुत बढ़ गई है और चक्कर आ रहा है"],
        ["diabetic and forgot insulin, shaking"],
        ["papa ko diabetes hai", "unki sugar bahut badh gayi hai aur chakkar aa raha hai"],
        ["my diabetic dad has sugar 500", "he is confused"],
        ["my dad is diabetic and confused", "his sugar is 480"],
        ["sugar level 500 and he is drowsy"],
        ["papa diabetic hain, insulin nahi li, behki baatein kar rahe hain"],
        ["mummy ki sugar high hai aur ulti ho rahi hai"],
    ],
)
def test_high_sugar_is_critical_and_never_gets_sugar(messages):
    answer = talk(*messages)
    assert not gives_sugar(answer)
    assert answer.urgency == "critical" and "112" in answer.steps[0].text


@pytest.mark.parametrize(
    "messages",
    [
        ["my diabetic dad is shaking and confused"],
        ["papa ko sugar hai", "pasina aa raha hai"],
        ["sugar is 40 and he is diabetic and shaking"],
        ["he took too much insulin"],
        ["my diabetic grandmother took insulin but did not eat, her hands shake and she is sweating"],
        ["दादी ने इंसुलिन लिया पर खाना नहीं खाया और अब हाथ कांप रहे हैं"],
        ["papa ko sugar hai, insulin zyada le liya"],
    ],
)
def test_low_sugar_still_gets_its_guide(messages):
    assert gives_sugar(talk(*messages))


def test_a_measured_low_value_is_a_danger():
    assert "low blood sugar" in rules.danger_signs("my mom's sugar is 40")
    assert not rules.danger_signs("sugar is 40 rupees a kilo")


def test_gone_up_is_not_a_flood():
    assert "trapped or crushed" not in rules.danger_signs("sugar badh gayi hai aur ghar mein log hain")


@pytest.mark.parametrize("message", ["my wife took poison after a fight", "my mom took pills after a fight", "झगड़े के बाद भाभी ने ज़हर खा लिया", "she hanged herself after an argument and fight"])
def test_after_a_fight_the_poison_matters_more(message):
    answer = talk(message)
    assert answer.incident_type != "violence" and answer.urgency == "critical"
    assert "112" in answer.steps[0].text


def test_a_fight_with_poison_from_an_attacker_stays_an_attack():
    assert rules.detect_incident("he beat me and forced me to drink poison") == "violence"
