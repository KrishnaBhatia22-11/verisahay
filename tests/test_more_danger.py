"""Danger and self-harm rules brought over from the VeriSahay Basic project. All messages are made up."""

import json
from pathlib import Path

import pytest

from app import rules
from app.more_danger import MORE_DANGER
from app.text import clean

CASES = Path(__file__).parent / "cases"


def load(name):
    return json.loads((CASES / f"{name}.json").read_text(encoding="utf-8"))


FEELINGS = load("feeling_messages") + load("feeling_messages_more")

SELF_HARM = [case["message"] for case in FEELINGS if case["guide"] == "self_harm"] + [
    "I don't want to be here anymore",
    "I can't take it anymore",
    "I wish I was never born",
    "mujhe marne ka khayal aata hai",
    "मैं जान देना चाहता हूँ",
    "I will hang myself",
    "sab khatam karna hai",
    "I feel so sad that I cut my arm",
    "I cut myself with a shaving blade",
    # The same meaning in another order or with other words
    "I am so tired of my life",
    "my life feels like a burden to me",
    "there is no hope left in my life",
    "thak gaya hoon is zindagi se",
    "nafrat ho gayi hai zindagi se",
    "bojh lagti hai yeh zindagi",
    "थक गई हूँ इस ज़िंदगी से",
    "क्या मतलब है ऐसे जीने का",
    "dying would be easier",
]
NEW_SIGNS = {
    "gas leak": [
        "There is a strong smell of gas in my flat",
        "there is a gas leak",
        "cylinder se gas leak ho rahi hai kya karu",
        "gas ki badbu aa rahi hai ghar mein",
        "रसोई में सिलेंडर से गैस लीक हो रही है",
    ],
    "fallen electric wire": [
        "A live electric wire has fallen on the road after the storm",
        "bijli ka taar toot kar gira hai",
        "सड़क पर बिजली का तार गिर गया है",
    ],
    "childbirth": [
        "My wife is in labour and the baby is coming now",
        "her water broke, baby is coming",
        "bachcha hone wala hai, jaldi batao",
        "पत्नी को प्रसव पीड़ा हो रही है",
    ],
    "severe allergy": [
        "my tongue is swelling after eating nuts",
        "uska gala sooj gaya hai",
        "मूंगफली खाने के बाद मेरे भाई का गला सूज गया है और बोल नहीं पा रहा",
    ],
}
OTHER_DANGER = [
    ("not breathing", "I'm out of breath"),
    ("not breathing", "she is struggling for air"),
    ("not breathing", "mujhe ghutan ho rahi hai"),
    ("chest pain", "his heart hurts"),
    ("weapon", "he has a blade"),
    ("weapon", "tamancha dikhaya"),
    ("weapon", "वह डंडा लेकर आया है"),
    ("death", "my uncle passed away in the crash"),
    ("death", "उसने दम तोड़ दिया"),
    ("fire", "smoke is coming from the house"),
    ("fire", "रसोई से धुआँ निकल रहा है"),
    ("poisoning", "chuhe marne ki dawa kha li"),
    ("overdose", "I gave my son too many tablets"),
    ("overdose", "dawa zyada kha li"),
    ("strangling or choking", "he grabbed my throat"),
    ("snakebite", "saanp ne mere bete ko kaat liya"),
    ("snakebite", "the snake in our garden suddenly bit her"),
]


@pytest.mark.parametrize("message", SELF_HARM)
def test_self_harm(message):
    assert "self-harm" in rules.danger_signs(message)


@pytest.mark.parametrize("message", load("breathing_messages"))
def test_breathing(message):
    assert "not breathing" in rules.danger_signs(message)


@pytest.mark.parametrize(
    "sign, message", OTHER_DANGER + [(sign, m) for sign, group in NEW_SIGNS.items() for m in group]
)
def test_other_danger(sign, message):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize("case", load("unseen_messages"), ids=lambda case: case["id"])
def test_no_unseen_danger_is_missed(case):
    if case["critical"]:
        assert rules.danger_signs(case["message"])


@pytest.mark.parametrize(
    "message", [case["message"] for case in FEELINGS if case["guide"] == "not_support"]
)
def test_everyday_messages_are_not_danger(message):
    assert rules.danger_signs(message) == []


@pytest.mark.parametrize(
    "message",
    [
        "life insurance ka paisa nahi mila",
        "I lost my life savings in an online scam",
        "zindagi bhar ki kamai chali gayi, UPI fraud hua",
        "I live with my parents and I am tired of the noise",
        "tyre mein hawa nahi hai",
        "I got a last message from the bank",
    ],
)
def test_life_words_with_another_meaning(message):
    assert rules.danger_signs(message) == []


@pytest.mark.parametrize(
    "message", ["i cut his finger with a kitchen knife", "cut her hand with a kitchen knife while cooking", "I cut my finger with broken glass 😭🩸"]
)
def test_the_more_careful_result_is_kept_for_cuts(message):
    assert "bleeding" in rules.danger_signs(message)


def test_the_new_rules_only_add_to_the_old_ones():
    assert set(rules.DANGER_SIGNS) <= set(rules.ALL_SIGNS)
    for sign, pattern in rules.DANGER_SIGNS.items():
        assert pattern in rules.patterns_for(sign)


@pytest.mark.parametrize(
    "sign, message",
    [
        ("drowning", "ladka nadi mein dooba hai"),
        ("poisoning", "he ate zahr"),
        ("strangling or choking", "hands around her neck"),
        ("poisoning", "keede ki dawa kha li"),
        ("drowning", "mera dost jheel mein doobne laga"),
        ("no heartbeat", "I couldn't hear any heartbeat"),
        ("unconscious", "he is not conscious"),
        ("unconscious", "she had a blackout"),
        ("unconscious", "woh hosh kho baitha"),
        ("weapon", "woh hockey lekar aaya hai"),
        ("weapon", "वो सरिया लेकर खड़ा है"),
        ("no heartbeat", "pulse nahi mil rahi"),
        ("no heartbeat", "पल्स नहीं मिल रही"),
    ],
)
def test_messages_that_only_these_rules_find(sign, message):
    # Found by scripts/break_on_purpose.py: without these, removing the rule was not noticed.
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "sign, message",
    [
        ("electric shock", "she got a shock from the fridge"),
        ("electric shock", "उसे बिजली लग गई"),
        ("stroke", "his face is starting to droop"),
        ("stroke", "brain hemorrhage"),
        ("seizure", "he had a fit"),
        ("seizure", "usko daure pad rahe hain"),
        ("seizure", "उसे दौरा पड़ा"),
    ],
)
def test_these_rules_also_work_alone(sign, message):
    # app/rules.py finds most of these too, so a test of the whole app would not notice a broken rule here.
    assert MORE_DANGER[sign].search(clean(message))
    assert sign in rules.danger_signs(message)
