import re
from typing import get_args

import pytest

from app.contacts import ALL_CONTACTS
from app.replies import (
    CALL_NOW,
    CHAT_IS_SAFE,
    FOR_THE_USER,
    LABEL,
    LOW_MOOD_STEP,
    NOBODY_ANSWERS,
    NOTICE,
    REPLIES,
    RIGHTS,
    RIGHTS_LABEL,
    ROAD_SELF_STEP,
    STUCK_QUESTION,
    STUCK_STEP,
    UNDER_ONE_QUESTION,
)
from app.schemas import IncidentType, Language
from scripts.build_replies_review import OUTPUT, render

LANGUAGES = set(get_args(Language))
KNOWN_NUMBERS = {contact.number for contact in ALL_CONTACTS}
GUIDES = {
    "choking", "choking_baby", "burn", "seizure", "poisoning", "snakebite", "electric_shock", "gas_leak", "drowning",
    "heart_attack", "stroke", "severe_allergy", "head_injury", "low_sugar", "animal_bite",
    "chemical_burn", "chemical_eye", "heatstroke", "nosebleed", "asthma_attack", "severed_part", "ill_baby", "swallowed_object",
}
# Numbers that are no helpline, such as "5 blows". They are listed one by one, so a new number needs a decision.
OTHER_NUMBERS = {
    "choking": {"5"},
    "choking_baby": {"5"},
    "burn": {"20"},
    "seizure": {"5"},
    "severe_allergy": {"5"},
    "low_sugar": {"3", "15"},
    "animal_bite": {"15"},
    "chemical_burn": {"1"},
    "chemical_eye": {"20"},
    "heatstroke": {"30"},
    "nosebleed": {"10", "15"},
    "asthma_attack": {"1", "30", "60", "10", "2"},
    "ill_baby": {"38", "3", "39", "6", "36", "12"},
    "chat_is_safe": {"60"},
    "rights: fraud_2027": {"1", "2027", "5"},
    "under_one_question": {"1"},
}


def reply_parts(reply):
    return [reply.text, *reply.steps, *([reply.question] if reply.question else [])]


# (where, language, text) for every sentence the app can show.
SENTENCES = [
    (key, language, part)
    for key, by_language in [*REPLIES.items(), *FOR_THE_USER.items()]
    for language, reply in by_language.items()
    for part in reply_parts(reply)
] + [
    (name, language, text)
    for name, shared in {
        **CALL_NOW,
        "notice": NOTICE,
        "nobody_answers": NOBODY_ANSWERS,
        "chat_is_safe": CHAT_IS_SAFE,
        "low_mood": LOW_MOOD_STEP,
        "stuck": STUCK_STEP,
        "road_self": ROAD_SELF_STEP,
        "stuck_question": STUCK_QUESTION,
        "label": LABEL,
        "rights_label": RIGHTS_LABEL,
        "under_one_question": UNDER_ONE_QUESTION,
        **{f"rights: {name}": texts for name, texts in RIGHTS.items()},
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
        "missing_child",
        "domestic_violence_witness",
        *GUIDES,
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
        # The same numbers, in the same step, in every language. The order of words differs.
        assert [sorted(digits(p)) for p in reply_parts(reply)] == [sorted(digits(p)) for p in reply_parts(english)]


@pytest.mark.parametrize("key", FOR_THE_USER)
def test_the_guide_for_the_user_has_the_same_steps_and_numbers(key):
    assert set(FOR_THE_USER[key]) == LANGUAGES
    for language, own in FOR_THE_USER[key].items():
        usual = REPLIES[key][language]
        assert len(own.steps) == len(usual.steps)
        assert [set(digits(p)) for p in own.steps] == [set(digits(p)) for p in usual.steps]
        about_them = {
            "english": r"\b(?:the person|the injured|(?<!someone near you to help\. )they are|them)\b",
            "hindi": r"व्यक्ति|उन्हें|उनकी मदद|उनके पास",
            "hinglish": r"vyakti|unhein|unki madad|unke paas",
        }[language]
        assert not [part for part in reply_parts(own) if re.search(about_them, part, re.I)]


def test_the_hinglish_is_simple():
    for by_language in [*REPLIES.values(), *FOR_THE_USER.values()]:
        for part in reply_parts(by_language["hinglish"]):
            assert not re.search(r"shishu|tvacha|garbhvati|gambhir|nirdesh", part, re.I)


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
        assert not re.search(r"[A-Za-z]", text.replace("cybercrime.gov.in", "").replace("AIR या MART", ""))
    else:
        assert text.replace("°C", "C").isascii()


@pytest.mark.parametrize("where, language, text", SENTENCES)
def test_every_number_exists_in_contacts(where, language, text):
    assert set(digits(text)) - OTHER_NUMBERS.get(where, set()) <= KNOWN_NUMBERS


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


@pytest.mark.parametrize("name", RIGHTS)
def test_rights_have_the_same_numbers_in_every_language(name):
    assert len({tuple(sorted(digits(text))) for text in RIGHTS[name].values()}) == 1


def test_no_text_claims_a_review():
    for _, language, text in SENTENCES:
        if language == "english":
            assert not re.search(r"verified|expert[- ]review|medically review", text, re.I)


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
