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
    # Krishna decided: if this is the only danger word, the message is urgent. See docs/DECISIONS.md.
    assert reply["urgency"] == "urgent" and "112" in numbers(reply)
    assert rules.danger_signs(message) == []


@pytest.mark.parametrize(
    "message",
    ["strange", "a stranger is here", "strangers keep looking at me", "she is acting strangely", "my cousin feels strange",
     "a stranger took my otp 3 weeks ago", "strange calls about my upi two months ago"],
)
def test_a_stranger_alone_is_urgent_and_never_normal(message):
    reply = chat(message)
    assert reply["urgency"] == "urgent" and "112" in numbers(reply)
    assert client.post("/v1/triage", json={"message": message}).json()["urgency"] == "urgent"


@pytest.mark.parametrize(
    "message",
    ["a stranger has a knife", "a stranger grabbed my throat", "a stranger is choking me", "a stranger is following me",
     "strange, she is not breathing", "a stranger tried to strangle me"],
)
def test_a_stranger_and_another_danger_is_critical(message):
    reply = chat(message)
    assert reply["urgency"] == "critical" and numbers(reply)[0] == "112"


def test_a_stranger_does_not_lower_a_critical_session():
    first = chat("my father is not breathing")
    assert chat("a stranger is helping us", session_id=first["session_id"])["urgency"] == "critical"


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


@pytest.mark.parametrize(
    "message, words",
    [
        ("I feel like a stranger in this city", "emotional_support"),
        ("I feel like a complete stranger here", "emotional_support"),
        ("my friend feels like an outsider", "emotional_support_other"),
    ],
)
def test_feeling_like_a_stranger_is_about_the_user(message, words):
    assert chat(message)["reply"] == core.REPLIES[words]["english"].text
