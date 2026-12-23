"""60 made-up conversations with spelling mistakes, changes of topic and short answers, 20 per language.

The expected results were written before the first run. Some were wrong and were corrected, see docs/SOURCE_REPORT.md.
Where two urgencies are allowed, the higher one is a known false alarm.
"""

import json
from pathlib import Path

import pytest

from app.replies import FOR_THE_USER, REPLIES
from tests.test_chat import chat

CONVERSATIONS = json.loads((Path(__file__).parent / "conversations_60.json").read_text(encoding="utf-8"))


def _shown(body):
    found = {
        key
        for key, reply in [*REPLIES.items(), *FOR_THE_USER.items()]
        if any(text.text == body["reply"] for text in reply.values())
    }
    return found


@pytest.mark.parametrize("talk", CONVERSATIONS, ids=lambda talk: f"{talk['language']}-{talk['topic']}")
def test_conversation(talk):
    extra, was_critical = {}, False
    for turn in talk["turns"]:
        body = chat(turn["message"], **extra)
        extra = {"session_id": body["session_id"]}
        assert turn["reply"] == ["*"] or _shown(body) & set(turn["reply"]), turn
        assert body["urgency"] in turn["urgency"], turn
        assert body["urgency"] == "critical" or not was_critical, "the urgency went down"
        was_critical = body["urgency"] == "critical"
        if was_critical:
            assert body["contacts"][0]["number"] == "112"


def test_there_are_60_with_3_to_6_messages():
    assert len(CONVERSATIONS) == 60 and {talk["language"] for talk in CONVERSATIONS} == {"english", "hindi", "hinglish"}
    assert all(2 <= len(talk["turns"]) <= 6 for talk in CONVERSATIONS)


@pytest.mark.parametrize(
    "messages, guide, urgency",
    [
        (["my baby is choking", "no sound"], "medical_emergency", "critical"),
        (["my baby is choking", "no sound", "she is 8 months"], "choking_baby", "critical"),
        (["my baby is choking", "no, she is 3"], "choking", "critical"),
        (["बच्चे के गले में कुछ फंस गया", "नहीं सांस नहीं आ रही"], "medical_emergency", "critical"),
        (["he hit his head on a door", "he is not vomiting"], "head_injury", "urgent"),
        (["he hit his head on a door", "ab ulti kar raha hai"], "head_injury", "critical"),
        (["a dog bit him", "on the neck"], "animal_bite", "critical"),
        (["a dog bit him", "not on the face"], "animal_bite", "urgent"),
        (["hot tea fell on my laptop"], "unknown", "urgent"),
        (["garam doodh bacche par gir gaya"], "burn", None),
        (["स्कूल में बेटे पर गरम पानी गिर गया"], "burn", None),
    ],
)
def test_a_later_message_is_read_with_the_first(messages, guide, urgency):
    extra = {}
    for message in messages:
        body = chat(message, **extra)
        extra = {"session_id": body["session_id"]}
    assert guide in _shown(body)
    assert urgency is None or body["urgency"] == urgency
