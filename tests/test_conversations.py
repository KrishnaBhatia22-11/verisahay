"""Who needs help, feelings, vehicle damage and follow-up questions. All messages are made up."""

import re

import pytest

from app import core
from app.replies import (
    BLEEDING_STEP,
    CALL_NOW,
    FOR_THE_USER,
    LOW_MOOD_STEP,
    ON_PHONE_QUESTION,
    REPLIES,
    ROAD_SELF_STEP,
    STUCK_QUESTION,
    STUCK_STEP,
)
from tests.test_chat import chat, clock, numbers, triage, uses_reply, without_rights  # noqa: F401
from tests.test_more_danger import FEELINGS


def step_texts(body):
    return [step["text"] for step in body["steps"]]


def has_text(body, key):
    return body["reply"] == REPLIES[key][body["language"]].text


def follow_up(first, *later):
    body = chat(first)
    for message in later:
        body = chat(message, session_id=body["session_id"])
    return body


# --- who needs help

SELF = [
    "I can't breathe", "I am bleeding", "I took too many pills",
    "I am in labour", "Mere ko saans nahi aa rahi", "mera khoon beh raha hai",
    "mera dam ghut raha hai", "मुझे साँस नहीं आ रही", "मेरी साँस फूल रही है", "I have a fever",
    "mujhe bukhar hai", "मुझे बुखार है",
]
OTHER = [
    "He is not breathing", "my father can't breathe", "I found a man unconscious on the road",
    "my wife is in labour",
    "mere papa ko saans nahi aa rahi", "meri saas ko saans nahi aa rahi", "main ghar par hoon, papa behosh hain",
    "मेरे पिता को साँस नहीं आ रही", "वह साँस नहीं ले रहा", "my mother has a fever",
]
UNCLEAR = ["saans nahi aa rahi", "khoon beh raha hai", "खून बह रहा है"]
ABOUT_ANOTHER = re.compile(r"the person|the injured person|\bthey are\b|vyakti|व्यक्ति")


@pytest.mark.parametrize("message", SELF)
def test_the_reply_speaks_to_the_user(message):
    body = chat(message)
    assert has_text(body, "medical_self")
    assert not ABOUT_ANOTHER.search(" ".join([body["reply"], *step_texts(body), body["next_question"] or ""]))
    assert body["user_role"] == "unknown"


@pytest.mark.parametrize(
    "message, key",
    [("my chest hurts a lot", "heart_attack"), ("mujhe seene mein dard hai", "heart_attack"),
     ("मेरे सीने में दर्द है", "heart_attack"), ("a snake bit me", "snakebite")],
)
def test_a_guide_for_the_user_also_says_to_get_someone(message, key):
    body = chat(message)
    alone = REPLIES["medical_self"][body["language"]]
    assert body["reply"] == FOR_THE_USER[key][body["language"]].text
    assert not ABOUT_ANOTHER.search(" ".join([body["reply"], *step_texts(body), body["next_question"] or ""]))
    assert set(FOR_THE_USER[key][body["language"]].steps) <= set(step_texts(body)) and body["urgency"] == "critical"
    assert "112" in step_texts(body)[0] and step_texts(body)[1] == alone.steps[1]
    assert body["next_question"] == alone.question


@pytest.mark.parametrize(
    "message, key",
    [("help me, my friend is choking", "choking"), ("I am with my mother and she has chest pain", "heart_attack"),
     ("chest pain", "heart_attack"), ("सीने में दर्द", "heart_attack"), ("my teacher is having chest pain", "heart_attack")],
)
def test_a_guide_for_someone_else(message, key):
    body = chat(message)
    assert uses_reply(body, key) and body["urgency"] == "critical"
    assert REPLIES["medical_self"][body["language"]].steps[1] not in step_texts(body)


@pytest.mark.parametrize("message", OTHER)
def test_the_reply_speaks_about_someone_else(message):
    assert has_text(chat(message), "medical_emergency")


@pytest.mark.parametrize("message", UNCLEAR)
def test_unclear_uses_words_that_fit_both(message):
    body = chat(message)
    assert has_text(body, "medical_unclear")
    assert body["urgency"] == "critical"


def test_who_is_remembered_and_can_be_told_later():
    assert has_text(follow_up("mujhe saans nahi aa rahi", "please help"), "medical_self")
    assert has_text(follow_up("I can't breathe", "chest pain"), "medical_self")
    assert has_text(follow_up("saans nahi aa rahi", "mere papa ko"), "medical_emergency")


def test_a_road_accident_for_the_user():
    body = chat("I had a bike accident and I am bleeding")
    road = REPLIES["road_accident"]["english"]
    assert step_texts(body) == [*road.steps[:3], ROAD_SELF_STEP["english"]]
    assert body["next_question"] == REPLIES["medical_self"]["english"].question


# --- feelings


@pytest.mark.parametrize(
    "case", [c for c in FEELINGS if c["guide"].startswith("emotional")], ids=lambda c: c["message"]
)
def test_feelings(case):
    body = chat(case["message"])
    if "dil bahut bhaari" in case["message"]:
        assert body["urgency"] == "critical"  # may be chest pain, so the more careful reply is kept
        return
    assert uses_reply(body, case["guide"])
    assert numbers(body) == ["14416", "112"]
    assert (body["urgency"], body["incident_type"]) == ("urgent", "unknown")
    quick = triage(case["message"])
    assert quick["call_now"] == CALL_NOW[case["guide"]][body["language"]]
    assert "112" in quick["call_now"]


@pytest.mark.parametrize("case", [c for c in FEELINGS if c["guide"] == "not_support"], ids=lambda c: c["message"])
def test_everyday_messages_get_no_support_reply(case):
    body = chat(case["message"])
    assert not has_text(body, "emotional_support") and not has_text(body, "sharing")


@pytest.mark.parametrize(
    "message, key",
    [
        ("I am so sad, I want to die", "self_harm"),
        ("I am so stressed and I can't breathe", "medical_self"),
        ("I am sad because my husband beats me", "domestic_violence"),
        ("I am very stressed, I lost money in a UPI scam", "cyber_fraud"),
        ("I am stressed and I have a fever", "medical_self"),
        ("some men attacked me and I keep crying", "violence"),
    ],
)
def test_the_order_of_replies(message, key):
    assert has_text(chat(message), key)


def test_a_feeling_never_lowers_a_session():
    assert has_text(follow_up("accident, he is bleeding", "I am so stressed"), "road_accident")
    assert follow_up("accident, he is bleeding", "I am so stressed")["urgency"] == "critical"


def test_support_stays_for_the_next_message_and_self_harm_still_wins():
    assert uses_reply(follow_up("I am very lonely", "ok thanks"), "emotional_support")
    assert has_text(follow_up("I am very lonely", "I don't want to live"), "self_harm")


# --- sharing something personal

SHARING = [
    "Can I share my breakup story with you?",
    "I need someone to talk to",
    "mujhe kuch personal share karna hai",
    "क्या मैं आपसे अपने मन की बात कह सकती हूँ?",
]


@pytest.mark.parametrize("message", SHARING)
def test_sharing(message):
    body = chat(message)
    assert uses_reply(body, "sharing")
    assert "14416" in body["reply"]
    assert numbers(body) == ["14416", "112"]
    assert body["urgency"] == "urgent"
    assert triage(message)["urgency"] == "urgent"


@pytest.mark.parametrize(
    "answer",
    ["no", "No.", "nope", "not really", "I don't feel safe", "nahi", "safe nahi hoon", "mujhe dar lag raha hai",
     "नहीं", "सुरक्षित नहीं हूँ", "no, I am scared", "yes but I am scared"],
)
def test_not_feeling_safe_is_critical(answer):
    session = chat(SHARING[0])["session_id"]
    body = chat(answer, session_id=session)
    assert has_text(body, "self_harm")
    assert body["urgency"] == "critical"
    assert numbers(body) == ["112", "14416"]
    assert triage("ok", session_id=session)["danger_signs"] == ["not safe"]
    for later in ["ok", "yes I am safe", "thanks"]:
        assert chat(later, session_id=session)["urgency"] == "critical"


@pytest.mark.parametrize("answer", ["yes", "Yes, I am safe", "haan", "main safe hoon", "हाँ", "मैं सुरक्षित हूँ"])
def test_feeling_safe_keeps_14416(answer):
    body = follow_up(SHARING[0], answer)
    assert has_text(body, "sharing")
    assert numbers(body) == ["14416", "112"]
    assert body["next_question"] is None
    assert body["urgency"] == "urgent"


@pytest.mark.parametrize("answer", ["maybe", "I don't know", "pata nahi", "hmm", "पता नहीं", "ok", "no idea", "yes and no"])
def test_an_unclear_answer_is_not_asked_twice_and_lowers_nothing(answer):
    session = chat(SHARING[0])["session_id"]
    body = chat(answer, session_id=session)
    assert has_text(body, "sharing")
    assert body["next_question"] is None
    assert body["urgency"] == "urgent"
    # A clear "no" still counts later.
    assert chat("no", session_id=session)["urgency"] == "critical"


def test_a_no_after_a_feeling_still_counts():
    body = follow_up(SHARING[0], "I am so sad since we broke up", "no, I am not safe")
    assert has_text(body, "self_harm")


@pytest.mark.parametrize(
    "answer, key",
    [
        ("yes, but I want to die", "self_harm"),
        ("yes I am safe but my father is not breathing", "medical_emergency"),
        ("no, my husband beats me", "domestic_violence"),
    ],
)
def test_a_new_danger_wins_over_an_answer(answer, key):
    body = follow_up(SHARING[0], answer)
    assert has_text(body, key)
    assert body["urgency"] == "critical"


# --- vehicle damage


@pytest.mark.parametrize(
    "message",
    ["my scooter hit a wall and the mirror is broken", "My car has a dent", "meri gaadi deewar se takra gayi, bumper toot gaya",
     "मेरी कार में डेंट आ गया है"],
)
def test_vehicle_damage(message):
    body = chat(message)
    assert uses_reply(body, "road_damage")
    assert (body["incident_type"], body["urgency"]) == ("road_accident", "urgent")
    assert not {*BLEEDING_STEP.values(), *STUCK_STEP.values()} & set(step_texts(body))
    assert triage(message)["call_now"] == CALL_NOW["road_damage"][body["language"]]


def test_nobody_hurt_was_already_said():
    body = chat("my car had an accident, nobody is hurt, bumper broken")
    assert has_text(body, "road_damage")
    assert body["next_question"] is None


@pytest.mark.parametrize("answer", ["yes", "my leg hurts", "haan", "mere bhai ko chot lagi hai", "हाँ", "maybe", "no but my neck hurts"])
def test_someone_is_hurt_or_it_is_unclear(answer):
    assert has_text(follow_up("My car has a dent", answer), "road_accident")


@pytest.mark.parametrize("answer", ["no", "nobody is hurt", "nahi", "kisi ko chot nahi lagi", "नहीं", "everyone is fine"])
def test_nobody_is_hurt(answer):
    body = follow_up("My car has a dent", answer)
    assert has_text(body, "road_damage")
    assert body["next_question"] is None
    assert body["urgency"] == "urgent"


def test_damage_is_never_used_after_an_accident_or_for_a_person():
    assert has_text(follow_up("there was an accident", "my car has a dent"), "road_accident")
    for message in ["my car hit a man, bumper broken", "I was hit by a car", "a car accident, bumper broken"]:
        assert has_text(chat(message), "road_accident")
    body = follow_up("My car has a dent", "no", "he is bleeding")
    assert has_text(body, "road_accident") and body["urgency"] == "critical"


# --- something stuck in the wound


@pytest.mark.parametrize(
    "message, key",
    [
        ("bike accident, a metal rod is stuck in his leg, he is bleeding", "road_accident"),
        ("accident hua, uske pair mein sariya ghus gaya", "road_accident"),
        ("some men attacked him, a knife is stuck in his stomach", "violence"),
        ("झगड़ा हुआ, उसके पेट में चाकू घुस गया", "violence"),
    ],
)
def test_no_pressing_on_a_stuck_object(message, key):
    body = chat(message)
    language = body["language"]
    expected = list(REPLIES[key][language].steps)
    expected[2] = STUCK_STEP[language]
    assert without_rights(body, key) == expected
    assert body["reply"] == (CALL_NOW["default"][language] if key == "road_accident" else REPLIES[key][language].text)


# --- small cuts: two questions, one at a time

CUT = "I cut my finger with broken glass, it is bleeding"
HEAVY = REPLIES["minor_cut"]["english"].question


def test_the_two_cut_questions_come_one_at_a_time():
    first = chat(CUT)
    assert first["next_question"] == HEAVY == "Is the bleeding heavy?"
    second = chat("no", session_id=first["session_id"])
    assert second["next_question"] == STUCK_QUESTION["english"] == "Is something stuck inside?"
    third = chat("no", session_id=first["session_id"])
    assert third["next_question"] is None
    for body in (first, second, third):
        assert has_text(body, "minor_cut")
        assert body["urgency"] == "urgent"  # never normal


def test_triage_before_each_chat_does_not_skip_a_question():
    session = chat(CUT)["session_id"]
    triage("no", session_id=session)
    assert chat("no", session_id=session)["next_question"] == STUCK_QUESTION["english"]


def test_yes_to_heavy_bleeding():
    body = follow_up(CUT, "yes")
    assert body["urgency"] == "critical"
    assert step_texts(body)[1] == BLEEDING_STEP["english"]


@pytest.mark.parametrize("answer", ["yes", "haan", "हाँ"])
def test_yes_to_something_stuck(answer):
    body = follow_up(CUT, "no", answer)
    assert body["urgency"] == "critical"
    assert step_texts(body)[1] in STUCK_STEP.values()
    assert not set(step_texts(body)) & set(BLEEDING_STEP.values())


@pytest.mark.parametrize("answer", ["maybe", "not sure", "pata nahi", "I think so"])
def test_an_unclear_cut_answer_is_critical(answer):
    assert follow_up(CUT, answer)["urgency"] == "critical"
    assert follow_up(CUT, "no", answer)["urgency"] == "critical"


def test_an_answer_that_says_nothing_is_asked_again():
    assert follow_up(CUT, "ok")["next_question"] == HEAVY
    assert follow_up(CUT, "no", "ok")["next_question"] == STUCK_QUESTION["english"]


def test_both_cut_answers_in_one_message():
    assert follow_up(CUT, "not heavy, nothing is stuck")["next_question"] is None
    assert follow_up(CUT, "nothing is stuck")["next_question"] == HEAVY


def test_a_new_danger_wins_over_a_cut_answer():
    body = follow_up(CUT, "no, but he is not breathing")
    assert body["urgency"] == "critical"
    assert has_text(body, "medical_emergency")


# --- questions already answered


def test_awake_and_breathing_is_not_asked_again():
    said = chat("my father is unconscious")
    assert said["next_question"] == ON_PHONE_QUESTION["english"]
    assert follow_up("there was a car accident", "yes, he is awake and breathing")["next_question"] == ON_PHONE_QUESTION["english"]
    assert follow_up("there was a car accident", "yes", "yes")["next_question"] is None


def test_not_awake_or_not_breathing_is_critical():
    first = chat("there was a car accident")
    assert first["urgency"] == "urgent"
    assert chat("no", session_id=first["session_id"])["urgency"] == "critical"


def test_unclear_answers_are_asked_again():
    question = REPLIES["road_accident"]["english"].question
    assert follow_up("there was a car accident", "I don't know")["next_question"] == question


def test_not_in_a_safe_place_is_critical():
    body = follow_up("some men attacked me", "no")
    assert has_text(body, "violence")
    assert body["urgency"] == "critical"
    assert body["next_question"] is None


def test_someone_with_you_is_not_asked_again():
    assert follow_up("I want to die", "yes")["next_question"] is None
    assert follow_up("I want to die", "I am alone")["next_question"] is None
    assert follow_up("I want to die", "ok")["next_question"] is not None


def test_when_the_money_left_is_not_asked_again():
    assert chat("mere account se paise kat gaye")["next_question"]
    assert follow_up("mere account se paise kat gaye", "aaj subah")["next_question"] is None
    assert chat("money was deducted from my account yesterday")["next_question"] is None


# --- new danger signs without a guide


@pytest.mark.parametrize(
    "message", ["there is smoke and fire here", "ghar mein aag lagi hai", "घर में आग लगी है", "my house is on fire"]
)
def test_danger_without_a_guide_says_call_112(message):
    body = chat(message)
    assert body["urgency"] == "critical"
    assert body["reply"] == CALL_NOW["default"][body["language"]]
    assert step_texts(body) == list(REPLIES["unknown"][body["language"]].steps)
    assert body["next_question"] == ON_PHONE_QUESTION[body["language"]]  # not "What happened?"


def test_sessions_keep_labels_only():
    body = follow_up("Can I share my breakup story zebrasecret with you?", "maybe zebrasecret")
    session = core.SESSIONS.get(body["session_id"])
    assert "zebrasecret" not in repr(session)
    assert session.support == "sharing" and session.pending == "feeling_safe"


# --- found by trying other conversations by hand


@pytest.mark.parametrize("message", ["she wants to die", "my friend wants to die", "he wanted to disappear forever", "she wishes she was dead"])
def test_someone_else_who_wants_to_die(message):
    assert has_text(chat(message), "self_harm")


def test_not_safe_in_other_words_and_after_a_yes():
    assert follow_up(SHARING[0], "he is safe but I am not")["urgency"] == "critical"
    assert follow_up(SHARING[0], "yes", "I don't feel safe anymore")["urgency"] == "critical"


def test_the_user_is_hurt_after_vehicle_damage():
    body = follow_up("My car has a dent", "no", "now my neck hurts")
    assert has_text(body, "road_accident")
    assert step_texts(body)[3] == ROAD_SELF_STEP["english"]


# --- the "unknown" reply also shows 14416


@pytest.mark.parametrize("message, language", [("asdf qwer", "english"), ("madad karo", "hinglish"), ("मदद करो", "hindi")])
def test_unknown_reply_ends_with_tele_manas(message, language):
    body = chat(message)
    assert body["language"] == language
    assert numbers(body) == ["112", "14416"]
    texts = step_texts(body)
    assert "112" in texts[0] and "14416" in texts[-1]
    assert texts == [*REPLIES["unknown"][language].steps, LOW_MOOD_STEP[language]]


@pytest.mark.parametrize(
    "message", ["my house is on fire", "there is a gas leak", "bijli ka taar gir gaya hai", "घर में आग लगी है"]
)
def test_no_tele_manas_when_a_danger_was_found(message):
    body = chat(message)
    expected = {"there is a gas leak": ["112", "1906"], "bijli ka taar gir gaya hai": ["112"]}
    assert numbers(body) == expected.get(message, ["112"])
    assert not any("14416" in text for text in step_texts(body))


def test_no_tele_manas_after_a_danger_in_the_session():
    assert numbers(follow_up("asdf qwer", "there is a gas leak", "asdf qwer")) == ["112", "1906"]


@pytest.mark.parametrize(
    "question, answer, signs",
    [
        ("heavy_bleeding", "yes", ["bleeding"]), ("object_stuck", "yes", ["bleeding"]), ("awake", "no", ["unconscious"]),
        ("safe_place", "no", ["not safe"]), ("safe_to_chat", "no", ["not safe"]), ("child_safe", "no", ["not safe"]),
        ("feeling_safe", "no", ["not safe"]), ("heavy_bleeding", "no", []), ("awake", "yes", []), ("company", "no", []),
    ],
)
def test_every_answer_that_means_danger_is_a_sign_by_itself(question, answer, signs):
    # Other rules often see the same danger. Each one must also work alone.
    assert core._signs_from_answers({question: answer}) == signs


@pytest.mark.parametrize("incident", ["cyber_fraud", "road_accident", "medical_emergency", "violence"])
def test_discreet_mode_stays_when_the_app_sends_another_incident(incident):
    first = chat("my husband beats me")
    later = chat("money is gone from my account", session_id=first["session_id"], incident_type=incident)
    assert later["incident_type"] == incident
    assert first["discreet_mode"] and later["discreet_mode"]
