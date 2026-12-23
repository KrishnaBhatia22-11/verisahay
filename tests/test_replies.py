import re
from typing import get_args

import pytest

from app.contacts import ALL_CONTACTS
from app.replies import CALL_NOW, LOW_MOOD_STEP, NOTICE, REPLIES, ROAD_SELF_STEP, STUCK_QUESTION, STUCK_STEP
from app.schemas import IncidentType, Language
from scripts.build_replies_review import OUTPUT, render

LANGUAGES = set(get_args(Language))
KNOWN_NUMBERS = {contact.number for contact in ALL_CONTACTS}


def reply_parts(reply):
    return [reply.text, *reply.steps, *([reply.question] if reply.question else [])]


# (where, language, text) for every sentence the app can show.
SENTENCES = [
    (key, language, part)
    for key, by_language in REPLIES.items()
    for language, reply in by_language.items()
    for part in reply_parts(reply)
] + [
    (name, language, text)
    for name, shared in {
        **CALL_NOW,
        "notice": NOTICE,
        "low_mood": LOW_MOOD_STEP,
        "stuck": STUCK_STEP,
        "road_self": ROAD_SELF_STEP,
        "stuck_question": STUCK_QUESTION,
    }.items()
    for language, text in shared.items()
]


def digits(text):
    return re.findall(r"\d+", text)  # also finds Hindi digits


def test_every_incident_type_and_special_reply_exists():
    assert set(REPLIES) == {
        *get_args(IncidentType),
        "self_harm",
        "refusal",
        "refusal_harm",
        "child_abuse",
        "minor_cut",
        "medical_self",
        "medical_unclear",
        "road_damage",
        "emotional_support",
        "emotional_support_other",
        "sharing",
    }


@pytest.mark.parametrize("by_language", [*REPLIES.values(), *CALL_NOW.values(), NOTICE])
def test_all_three_languages_exist(by_language):
    assert set(by_language) == LANGUAGES


@pytest.mark.parametrize("key", REPLIES)
def test_languages_match_step_by_step(key):
    english = REPLIES[key]["english"]
    assert english.steps
    for reply in REPLIES[key].values():
        assert len(reply.steps) == len(english.steps)
        assert (reply.question is None) == (english.question is None)
        # The same helplines, in the same place, in every language.
        assert [digits(p) for p in reply_parts(reply)] == [digits(p) for p in reply_parts(english)]


def test_only_refusals_and_emotional_support_have_no_question():
    no_question = {key for key in REPLIES if REPLIES[key]["english"].question is None}
    assert no_question == {
        "refusal",
        "refusal_harm",
        "emotional_support",
        "emotional_support_other",
    }


@pytest.mark.parametrize("where, language, text", SENTENCES)
def test_script_matches_the_language(where, language, text):
    assert text.strip()
    if language == "hindi":
        assert re.search(r"[\u0900-\u097F]", text)
        assert not re.search(r"[A-Za-z]", text)
    else:
        assert text.isascii()


@pytest.mark.parametrize("where, language, text", SENTENCES)
def test_every_number_exists_in_contacts(where, language, text):
    assert set(digits(text)) <= KNOWN_NUMBERS


@pytest.mark.parametrize("language", sorted(LANGUAGES))
def test_shared_sentences_mention_the_right_numbers(language):
    reused = {"road_damage", "emotional_support", "emotional_support_other", "sharing"}
    assert set(CALL_NOW) == {"default", "cyber_fraud", "domestic_violence", "minor_cut"} | reused
    for key in reused:
        assert digits(CALL_NOW[key][language]) == ["112"]
    assert digits(CALL_NOW["default"][language]) == ["112"]
    assert digits(CALL_NOW["cyber_fraud"][language]) == ["1930", "112"]
    assert digits(CALL_NOW["domestic_violence"][language]) == ["112"]
    assert digits(CALL_NOW["minor_cut"][language]) == ["112"]
    assert digits(NOTICE[language]) == []


def test_stuck_step_is_in_the_right_script():
    assert set(STUCK_STEP) == LANGUAGES
    assert not re.search(r"[A-Za-z]", STUCK_STEP["hindi"])
    assert STUCK_STEP["hinglish"].isascii()
    assert STUCK_STEP["english"] == (
        "If something is stuck in the wound, do not pull it out. "
        "Press firmly on either side of it, not on it."
    )


def test_review_file_matches_the_code():
    assert OUTPUT.read_text(encoding="utf-8") == render()
