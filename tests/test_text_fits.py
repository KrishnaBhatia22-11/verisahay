"""The urgency can be right and the text still wrong. Here the text must fit what happened."""

import pytest

from app import core
from app.replies import REPLIES
from app.schemas import ChatRequest


def chat(message):
    answer = core.chat(ChatRequest(message=message))
    return answer, core.SESSIONS.get(answer.session_id)


@pytest.mark.parametrize(
    "message",
    [
        "the baby fell into a bucket of water",
        "bachcha paani ki balti mein gir gaya",
        "बच्चा पानी की बाल्टी में गिर गया",
        "my child is drowning in the bathtub",
        "water is entering our house fast",
        "ghar mein paani tezi se bhar raha hai",
        "घर में पानी तेज़ी से भर रहा है",
    ],
)
def test_no_do_not_go_into_the_water_here(message):
    """A child in a bucket must be lifted out at once, not reached with a stick."""
    answer, session = chat(message)
    assert core._guide(session) != "drowning"
    assert answer.urgency == "critical" and "112" in answer.steps[0].text


def test_the_drowning_guide_stays_for_open_water():
    for message in ("a boy is drowning in the pond", "nadi mein koi doob raha hai", "नदी में कोई डूब रहा है"):
        assert core._guide(chat(message)[1]) == "drowning"


@pytest.mark.parametrize("message", ["he is hanging", "i found my brother hanging from the fan", "bhai pankhe se latak raha hai", "भाई पंखे से लटक रहा है", "usne phaansi laga li", "she jumped from the roof", "he shot himself", "woh chhat se kood gaya", "वह छत से कूद गया", "usne khud ko goli maar li"])
def test_somebody_who_hangs_needs_112_and_a_breathing_check(message):
    answer, session = chat(message)
    assert answer.urgency == "critical" and "self-harm" in session.danger_signs
    assert answer.reply in {REPLIES[key][answer.language].text for key in ("medical_emergency", "medical_unclear")}
    assert "14416" in {contact.number for contact in answer.contacts}


@pytest.mark.parametrize(
    "message",
    [
        "the taxi driver is taking me the wrong way", "the cab driver locked the doors", "they are asking for ransom", "he says he will burn me",
        "he locked the door and does not let me go", "i am kidnapped", "taxi driver mujhe galat raaste le ja raha hai", "वे फिरौती माँग रहे हैं",
    ],
)
def test_violence_now_gets_the_text_for_violence(message):
    answer, _ = chat(message)
    assert answer.incident_type in ("violence", "domestic_violence")
    assert answer.contacts[0].number == "112" and answer.urgency == "critical"


@pytest.mark.parametrize("message", ["pankhe se latak jaungi", "पंखे से लटकने का मन कर रहा है", "main phande se latak jaunga", "i want to hang myself", "he wants to hang himself"])
def test_a_wish_to_hang_oneself_keeps_the_talking_reply(message):
    answer, _ = chat(message)
    assert answer.reply == REPLIES["self_harm"][answer.language].text and answer.urgency == "critical"


def test_burned_on_purpose_is_self_harm():
    for message in ("he burned himself on purpose", "i burned myself on purpose"):
        assert "self-harm" in chat(message)[1].danger_signs
    for message in ("he burned himself by accident", "she burned herself with oil while cooking", "i jumped off the bus"):
        assert "self-harm" not in chat(message)[1].danger_signs
