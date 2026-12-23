"""Mistakes found in the second full review. The sentences here are not the ones that showed the mistake."""

import pytest

from app import core, rules
from tests.test_chat import chat, client, clock  # noqa: F401


def numbers(reply):
    return [contact["number"] for contact in reply["contacts"]]


@pytest.mark.parametrize(
    "message",
    ["a stranger called and I told him the otp", "strange calls about my upi", "I got a strange message and money is debited"],
)
def test_a_stranger_is_not_strangling(message):
    reply = chat(message)
    assert reply["incident_type"] == "cyber_fraud"
    assert "1930" in numbers(reply)
    # The word was critical before, and no danger rule may get weaker. See docs/PHASE2_REPORT.md.
    assert reply["urgency"] == "critical" and numbers(reply)[0] == "112"
    assert rules.danger_signs(message) == [rules.STRANGE_WORD]


@pytest.mark.parametrize(
    "message", ["he strangled her", "someone is strangling my friend", "a stranger tried to strangle me", "strangulation marks"]
)
def test_strangling_is_still_found(message):
    assert "strangling or choking" in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message", ["a boy I met online wants my pictures", "someone online keeps sending me dirty messages"]
)
def test_online_alone_is_not_about_money(message):
    assert chat(message)["incident_type"] != "cyber_fraud"


@pytest.mark.parametrize(
    "message",
    ["I paid online and nothing came", "online shopping mein paise gaye", "ऑनलाइन पैसे भेजे और कुछ नहीं आया", "online fraud", "I sent money to someone online"],
)
def test_online_with_money_is_fraud(message):
    assert chat(message)["incident_type"] == "cyber_fraud"


@pytest.mark.parametrize(
    "message",
    [
        "my wife locks me outside at night", "my husband pushed me against the wall", "my partner forces me to have sex",
        "my father in law threw me out of the house", "my husband burnt me with an iron", "my husband does not give me food",
        "pati mujhe kamre mein band kar dete hain", "saas mujhe khana nahi deti", "pati ne ghar se nikal diya",
        "pati ne dhakka diya mujhe", "pati zabardasti karta hai", "सास मुझे खाना नहीं देती", "पति ने कमरे में बंद कर दिया",
        "पति जबरदस्ती करते हैं", "my in laws keep asking for gold and money and beating me",
    ],
)
def test_control_and_force_at_home_is_abuse(message):
    reply = chat(message)
    assert reply["incident_type"] == "domestic_violence" and reply["discreet_mode"]
    assert reply["urgency"] != "normal" and "181" in numbers(reply)


@pytest.mark.parametrize(
    "message",
    ["my husband locked the car", "my mother gave me food", "my father pushed the car", "papa ne gate band kar diya", "my wife burnt the food"],
)
def test_normal_family_life_is_not_abuse(message):
    assert chat(message)["incident_type"] != "domestic_violence"


@pytest.mark.parametrize(
    "message", ["he pushed me and ran away", "a man grabbed me on the street", "some boy is touching me in the metro", "someone is blackmailing my sister"]
)
def test_force_by_others_is_violence(message):
    reply = chat(message)
    assert reply["incident_type"] == "violence" and "181" in numbers(reply)


@pytest.mark.parametrize(
    "message",
    ["there is a lot of smoke", "I see thick smoke here", "ghar mein dhuan hai", "घर में धुआं है", "so much smoke outside my room"],
)
def test_smoke_is_a_danger(message):
    assert "fire" in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["I want to stop smoking", "he smokes a lot", "no smoking area"])
def test_smoking_is_not_smoke(message):
    assert "fire" not in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    [
        "papa is lying on the ground and not answering", "she fell and is not speaking", "he is on the floor, he doesn't reply",
        "bhai gir gaya aur bol nahi raha", "dadi zameen par padi hai kuch jawab nahi deti", "दादा गिर गए और बोल नहीं रहे",
    ],
)
def test_down_and_not_talking_is_a_danger(message):
    assert chat(message)["urgency"] == "critical"


@pytest.mark.parametrize("message", ["my friend is not talking to me", "wo mujhse baat nahi karta", "he fell in love and is not talking about it"])
def test_not_talking_alone_is_not_unconscious(message):
    assert "unconscious" not in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    ["I am 13 and my cousin does dirty things to me", "im 11 years old, he did bad things with me", "main 13 saal ki hu, wo mere saath galat kaam karta hai", "मैं 12 साल की हूं वो मेरे साथ गंदा काम करता है"],
)
def test_a_child_who_says_it_in_simple_words(message):
    reply = chat(message)
    assert rules.CHILD_ABUSE in rules.danger_signs(message)
    assert numbers(reply)[:2] == ["112", "1098"] and reply["discreet_mode"]
