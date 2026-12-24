"""Whole conversations of 3 to 6 messages, from tests/conversations.json. Every message is made up."""

import json
from pathlib import Path

import pytest

from app import rules
from app.replies import CALL_NOW, ON_PHONE_QUESTION, REPLIES, STUCK_QUESTION
from app.sessions import LIFETIME
from tests.test_chat import chat, clock, triage  # noqa: F401

TALKS = json.loads(Path(__file__).with_name("conversations.json").read_text(encoding="utf-8"))


def text_of(key, language):
    # "danger": a danger that no single guide fits, so the reply only says to call 112 now.
    return CALL_NOW["default"][language] if key == "danger" else REPLIES[key][language].text


def play(talk, clock):
    """Yield every message with its answer and the answer before it."""
    before = None
    for turn in talk["messages"]:
        if turn.get("wait"):
            clock.now += LIFETIME + 1
            expired = before["session_id"]
            continue
        body = chat(turn["message"], session_id=before["session_id"] if before else None)
        yield turn, body, before
        before = body


def test_there_are_enough_conversations():
    assert len(TALKS) >= 40
    assert all(3 <= len(talk["messages"]) <= 6 for talk in TALKS)


@pytest.mark.parametrize("talk", TALKS, ids=lambda talk: talk["topic"])
def test_conversation(talk, clock):  # noqa: F811
    answered = set()
    for turn, body, before in play(talk, clock):
        seen = f"{turn['message']!r}: {body['urgency']}, {body['reply']!r}"
        assert body["language"] == turn.get("language") or rules.detect_language(turn["message"]), seen
        assert body["reply"] == text_of(turn["reply"], body["language"]), seen
        assert body["urgency"] == turn["urgency"], seen
        if before and body["session_id"] == before["session_id"]:
            if before["urgency"] == "critical":
                assert body["urgency"] == "critical", seen
        else:
            answered.clear()  # a new or an expired session
        if turn.get("answers_the_question"):
            assert before["next_question"], seen
            answered |= all_languages(before["next_question"])
        assert body["next_question"] not in answered, seen


def all_languages(question):
    """The same question in all three languages."""
    groups = [set(ON_PHONE_QUESTION.values()), set(STUCK_QUESTION.values())]
    groups += [{reply.question for reply in by_language.values()} for by_language in REPLIES.values()]
    return next(group for group in groups if question in group)


def test_a_late_triage_does_not_answer_the_next_question():
    session = chat("I cut my finger with a kitchen knife")["session_id"]
    body = chat("no", session_id=session)  # the bleeding is not heavy
    triage("no", session_id=session)  # the same message, but it arrives after chat
    assert body["next_question"] == STUCK_QUESTION["english"]
    again = chat("ok", session_id=session)
    assert again["next_question"] == STUCK_QUESTION["english"]


def test_an_expired_session_gets_a_new_id_and_keeps_nothing(clock):  # noqa: F811
    first = chat("my husband hits me, he has a knife")
    clock.now += LIFETIME + 1
    later = chat("hello", session_id=first["session_id"])
    assert later["session_id"] != first["session_id"]
    assert (later["urgency"], later["discreet_mode"]) == ("urgent", False)


@pytest.mark.parametrize(
    "message, key",
    [
        ("someone hit my parked car", "road_damage"),
        ("someone hit my car", "road_accident"),  # there may be people in it
        ("someone hit my car and my leg hurts", "road_accident"),
        ("someone hit me", "violence"),
        ("meri bike ko kisi ne thok diya, dent aa gaya", "road_damage"),
        ("kisi ne meri car ka bumper tod diya", "road_damage"),
        ("kisi ne meri car ka bumper tod diya, meri maa ko chot lagi", "road_accident"),
        ("my grandmother fell from the bed", "medical_emergency"),
        ("dadi gir gayi", "medical_emergency"),
        ("my phone fell from the table", "unknown"),
    ],
)
def test_found_with_conversations(message, key):
    body = chat(message)
    assert body["reply"] == text_of(key, body["language"])
