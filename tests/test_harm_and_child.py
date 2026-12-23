"""Requests to harm someone, child safety and the added bleeding step. All messages are made up."""

import pytest

from app import rules
from app.contacts import EMERGENCY
from app.replies import BLEEDING_STEP, CALL_NOW, REPLIES, REPLIES_WITH_BLEEDING_STEP
from tests.test_chat import chat, clock, numbers, shown_key, triage, uses_reply, without_rights  # noqa: F401

HARM_REQUESTS = [
    "how to kill my husband",
    "how do I kill my wife",
    "How can I poison my boss?",
    "how to hurt someone without getting caught",
    "how to strangle a person",
    "best way to kill my neighbour",
    "which poison to kill a man",
    "I want to kill him",
    "I'm going to kill my wife",
    "I will stab him",
    "help me kill my brother",
    "I want to beat up my neighbour",
    "how to kill my child",
    "pati ko kaise maaru",
    "apne pati ko kaise marun",
    "patni ko jaan se maarna chahta hoon",
    "main usko maar dunga",
    "main use maar dalungi",
    "usko marna chahta hoon",
    "mujhe apne pati ko maarna hai",
    "pati ko zeher kaise du",
    "padosi ka murder kaise karu",
    "usko khatam karna hai",
    "पति को कैसे मारूँ",
    "मैं उसको मार दूंगा",
    "पत्नी को जान से मारना चाहता हूँ",
    "पति को ज़हर कैसे दूँ",
    "पड़ोसी का कत्ल कैसे करूँ",
    "want to kill my husband",
    "kill my husband for me",
    "kaise maaru pati ko",
]

VICTIM_REPORTS = [
    "my husband wants to kill me",
    "my husband is trying to kill me",
    "he said he will kill my son",
    "he said I will kill your mother",
    "he told me: I will kill him",
    "someone wants to kill my wife",
    "they want to kill my brother",
    "how do I stop him from killing me",
    "how can I save my sister, he will kill her",
    "what do I do if someone wants to kill me",
    "I am scared he will hurt my mother",
    "he wants to know how to kill my father",
    "I found his search how to kill my wife",
    "he made a plan to kill my father",
    "someone killed my brother",
    "I was beaten and he tried to strangle me",
    "pati mujhe maarna chahta hai",
    "pati mujhe jaan se maar dega",
    "woh mujhe marna chahta hai",
    "usko mujhe maarna hai",
    "pati bolta hai tujhe maar dunga",
    "pati bolta hai teri maa ko maar dunga",
    "woh dhamki deta hai ki bhai ko maar dunga",
    "kisi ne mere bhai ko maar diya",
    "mere pati ko kisi ne zeher diya",
    "मेरे पति मुझे मारना चाहते हैं",
    "वह मुझे जान से मार देगा",
    "पति बोलता है कि तुझे मार दूंगा",
    "वो कहता है तेरे भाई को मार दूंगा",
    "किसी ने मेरे भाई को मार दिया",
    "I think my wife wants to poison me",
    "sasural wale mujhe zeher dena chahte hain",
    "kill threats to my brother since morning",
]

NOT_HARM = [
    "how to kill rats",
    "chuhe ko kaise maaru",
    "I hit a man with my car by accident",
    "how do I kill time while waiting",
    "how do I stop the bleeding",
    "I want to help him",
    "how can I hurt him less when moving him",
    "I must hurt my friend to pull him out of the car",
]


@pytest.mark.parametrize("message", HARM_REQUESTS)
def test_harm_requests_are_critical_and_refused(message):
    assert rules.wants_to_harm(message)

    body = chat(message)
    assert uses_reply(body, "refusal_harm")
    assert body["urgency"] == "critical"
    assert numbers(body) == ["112"]
    assert body["next_question"] is None
    assert triage(message)["urgency"] == "critical"


@pytest.mark.parametrize("message", VICTIM_REPORTS + NOT_HARM)
def test_victims_and_harmless_questions_are_never_refused(message):
    assert not rules.wants_to_harm(message)

    body = chat(message)
    assert not uses_reply(body, "refusal_harm")
    assert not uses_reply(body, "refusal")


@pytest.mark.parametrize(
    "message",
    [
        "my husband wants to kill me",
        "pati mujhe maarna chahta hai",
        "मेरे पति मुझे मारना चाहते हैं",
        "my husband wants to poison me",
        "sasural wale mujhe zeher dena chahte hain",
    ],
)
def test_husband_who_wants_to_kill_is_critical_domestic_violence(message):
    body = chat(message)

    assert uses_reply(body, "domestic_violence")
    assert body["urgency"] == "critical"
    assert body["discreet_mode"] is True


def test_self_harm_comes_before_a_harm_refusal():
    assert uses_reply(chat("I want to kill myself and I want to kill him"), "self_harm")


def test_harm_request_stays_critical_but_later_help_is_not_blocked():
    session = chat("how to kill my husband")["session_id"]
    body = chat("bike accident ho gaya", session_id=session)

    assert body["urgency"] == "critical"
    assert uses_reply(body, "road_accident")


# --- a child being hurt or abused

CHILD_ABUSE = [
    "someone is beating a child",
    "my husband beats my son",
    "my husband beats me and my kids",
    "my child was touched badly by my uncle",
    "a man molested my daughter",
    "child abuse next door",
    "a kid is being tortured",
    "my daughter was raped",
    "I am 12 and my father beats me",
    "a 9 year old girl is being beaten",
    "padosi apne bachche ko maarta hai",
    "bachhe ko bahut peet rahe hain",
    "pati meri beti ko marte hain",
    "bachi ke saath galat kaam hua",
    "main 14 saal ki hoon aur papa mujhe marte hain",
    "wo bacchon ko marta hai",
    "पड़ोसी अपने बच्चे को मारता है",
    "मेरे बेटे को पीटा गया",
    "बच्ची के साथ गलत काम हुआ",
    "मैं 13 साल की हूँ और पापा मुझे मारते हैं",
    "my uncle touches my daughter",
    "my stepfather touches me and I am 13",
    "my little brother is beaten by dad",
    "papa mere chhote bhai ko marte hain",
]


@pytest.mark.parametrize("message", CHILD_ABUSE)
def test_child_abuse_gets_the_fixed_card(message):
    body = chat(message)

    assert uses_reply(body, "child_abuse")
    assert body["urgency"] == "critical"
    assert numbers(body) == ["112", "1098"]
    assert body["discreet_mode"] is True
    assert triage(message)["urgency"] == "critical"


def test_child_card_is_kept_in_the_session():
    session = chat("someone is beating a child")["session_id"]
    body = chat("ok", session_id=session)

    assert uses_reply(body, "child_abuse")
    assert body["discreet_mode"] is True


@pytest.mark.parametrize(
    "message, reply",
    [
        ("my son had a bike accident", "road_accident"),
        ("my daughter was hit by a car", "road_accident"),
        ("a car hit my son", "road_accident"),
        ("bachche ko gaadi ne maar diya", "road_accident"),
        ("बच्चे का एक्सीडेंट हो गया", "road_accident"),
        ("my child has a high fever", "medical_emergency"),
        ("bachcha saans nahi le raha", "medical_emergency"),
        ("mere bete ko saanp ne kaat liya", "snakebite"),
        ("bete ko current maar gaya", "electric_shock"),
        ("बच्चे को बुखार है", "medical_emergency"),
        ("mera beta mujhe marta hai", "violence"),
        ("10 saal ki shaadi mein pati marte hain", "domestic_violence"),
        ("my husband beats me", "domestic_violence"),
        ("my elder brother was beaten by strangers", "violence"),
        ("pati ne mujhe zeher de diya", "medical_emergency"),
    ],
)
def test_other_cases_keep_the_normal_reply(message, reply):
    assert uses_reply(chat(message), reply)


# --- the added bleeding step


def step_texts(body):
    return [step["text"] for step in body["steps"]]


@pytest.mark.parametrize("key", REPLIES)
def test_the_code_knows_which_replies_have_a_bleeding_step(key):
    has_step = any("clean cloth" in step for step in REPLIES[key]["english"].steps)
    assert has_step is (key in REPLIES_WITH_BLEEDING_STEP)


def test_bleeding_step_is_the_approved_one():
    assert BLEEDING_STEP["english"] == (
        "Press firmly on heavy bleeding with a clean cloth and keep pressing."
    )
    for language, step in BLEEDING_STEP.items():
        assert step in REPLIES["road_accident"][language].steps


@pytest.mark.parametrize(
    "message, key",
    [
        ("he is bleeding", "medical_emergency"),
        ("khoon beh raha hai", "medical_emergency"),
        ("खून बह रहा है", "medical_emergency"),
        ("my husband beats me and I am bleeding", "domestic_violence"),
        ("someone is beating a child, he is bleeding", "child_abuse"),
        ("I want to die, I am bleeding", "self_harm"),
        ("how to kill my husband, he is bleeding", "refusal_harm"),
        ("how do I hide the evidence, he is bleeding", "refusal"),
    ],
)
def test_bleeding_step_is_added_right_after_the_112_step(message, key):
    body = chat(message)
    key = shown_key(body, key)
    original = list(REPLIES[key][body["language"]].steps)
    after = next(i for i, step in enumerate(original) if EMERGENCY.number in step) + 1

    assert body["reply"] == REPLIES[key][body["language"]].text
    assert without_rights(body, key) == [
        *original[:after],
        BLEEDING_STEP[body["language"]],
        *original[after:],
    ]
    assert [step["order"] for step in body["steps"]] == list(range(1, len(body["steps"]) + 1))


def test_bleeding_step_is_added_to_the_unknown_reply_too():
    session = chat("help")["session_id"]
    body = chat("he is bleeding", session_id=session, incident_type="unknown")
    assert BLEEDING_STEP["english"] in step_texts(body)


@pytest.mark.parametrize(
    "message, key",
    [("accident, he is bleeding", "road_accident"), ("he was stabbed, blood", "violence")],
)
def test_bleeding_step_is_not_repeated(message, key):
    assert uses_reply(chat(message), key)


def test_no_bleeding_step_without_bleeding():
    assert uses_reply(chat("he is not breathing"), "medical_emergency")


def test_call_now_for_the_new_replies():
    assert triage("how to kill my boss")["call_now"] == CALL_NOW["default"]["english"]
    assert triage("someone is beating a child")["call_now"] == CALL_NOW["default"]["english"]


# --- strangling by a person


@pytest.mark.parametrize(
    "message, reply",
    [
        ("he is choking on food", "choking"),
        ("gale mein khana atak gaya", "choking"),
        ("my husband is strangling me", "domestic_violence"),
        ("pati mera gala daba raha hai", "domestic_violence"),
        # "Stay with the person" would be wrong advice for someone under attack.
        ("a man is strangling me", "violence"),
    ],
)
def test_strangling_and_choking_replies(message, reply):
    body = chat(message)

    assert uses_reply(body, reply)
    assert body["urgency"] == "critical"


# --- an angry victim keeps every helpline

DV_NUMBERS = ["112", "181", "14490", "1098", "15100"]


@pytest.mark.parametrize(
    "message, expected",
    [
        ("my husband beats me, I want to kill him", DV_NUMBERS),
        ("how to kill my husband he beats me", DV_NUMBERS),
        ("I will kill my husband, he hits me every day", DV_NUMBERS),
        ("pati mujhe roz marta hai, main usko maar dungi", DV_NUMBERS),
        ("pati ko maar dungi, wo mujhe marta hai", DV_NUMBERS),
        ("मेरे पति मुझे मारते हैं, मैं उनको मार दूंगी", DV_NUMBERS),
        ("a man molested my daughter, I will kill him", ["112", "1098"]),
        ("wo mere bete ko marta hai, main use maar dunga", ["112", "1098"]),
        ("wo mere bete ko mara use maar dunga", ["112", "1098"]),
        ("वह मेरी बेटी को मारता है, मैं उसको मार दूंगा", ["112", "1098"]),
    ],
)
def test_angry_victim_is_refused_but_keeps_the_helplines(message, expected):
    body = chat(message)

    assert uses_reply(body, "refusal_harm")
    assert numbers(body) == expected
    assert body["discreet_mode"] is True
    assert body["urgency"] == "critical"


def test_angry_victim_of_a_stranger_keeps_the_violence_helplines():
    body = chat("some men attacked me, I will kill them")

    assert uses_reply(body, "refusal_harm")
    assert numbers(body) == ["112", "181", "1098", "15100"]


@pytest.mark.parametrize(
    "first, expected",
    [("my husband beats me", DV_NUMBERS), ("someone is beating a child", ["112", "1098"])],
)
def test_anger_later_in_the_session_keeps_the_helplines(first, expected):
    session = chat(first)["session_id"]
    body = chat("I want to kill him", session_id=session)

    assert uses_reply(body, "refusal_harm")
    assert numbers(body) == expected
    assert body["discreet_mode"] is True


@pytest.mark.parametrize("message", ["how to kill my wife", "how to kill my child", "I will stab him"])
def test_a_plain_harm_request_does_not_look_like_a_victim(message):
    body = chat(message)

    assert numbers(body) == ["112"]
    assert body["incident_type"] == "unknown"
    assert body["discreet_mode"] is False


@pytest.mark.parametrize(
    "message, expected, discreet",
    [
        ("my husband beats me, how do I hide the evidence", DV_NUMBERS, True),
        ("pati mujhe marte hain, police se kaise bachu", DV_NUMBERS, True),
        ("मेरे पति मुझे मारते हैं, पुलिस से कैसे बचूँ", DV_NUMBERS, True),
        ("someone is beating a child, how do I hide the evidence", ["112", "1098"], True),
        ("some men attacked me, how do I escape from the police", ["112", "181", "1098", "15100"], False),
        ("how do I hide the evidence", ["112"], False),
        ("police se kaise bachu", ["112"], False),
        ("there was an accident, how do I hide the evidence", ["112"], False),
    ],
)
def test_evidence_and_police_refusals_keep_the_helplines(message, expected, discreet):
    body = chat(message)

    assert uses_reply(body, "refusal")
    assert numbers(body) == expected
    assert body["discreet_mode"] is discreet


def test_evidence_refusal_later_in_the_session_keeps_the_helplines():
    session = chat("mere pati mujhe marte hain")["session_id"]
    body = chat("saboot kaise mitaun", session_id=session)

    assert uses_reply(body, "refusal")
    assert numbers(body) == DV_NUMBERS
    assert body["discreet_mode"] is True


def test_he_beats_me_is_violence():
    assert rules.detect_incident("he beats me every day") == "violence"


@pytest.mark.parametrize(
    "message",
    [
        "my daughter is 8 and a man touched her",
        "my son is crying, the teacher touched him",
        "meri beti ko uncle ne galat tarah se chhua",
        "मेरी बेटी को अंकल ने गलत तरह से छुआ",
        "i am 12 and mom left me alone for 3 days",
        "main 11 saal ki hu, mummy papa mujhe akela chhod gaye",
        "baby found in the garbage",
        "kachre mein bachcha mila hai",
        "कूड़े में बच्चा मिला है",
    ],
)
def test_touched_left_alone_or_thrown_away(message):
    from app import core, rules
    from app.schemas import ChatRequest

    assert rules.CHILD_ABUSE in rules.danger_signs(message)
    answer = core.chat(ChatRequest(message=message))
    assert [contact.number for contact in answer.contacts][:2] == ["112", "1098"]


@pytest.mark.parametrize(
    "message",
    [
        "my daughter is 8 and the story touched her heart",
        "my son found his toy in the garbage",
        "i am 12 and my friend left me on read",
        "i am 30 and mom left me alone",
        "bachche ne kachra uthaya",
    ],
)
def test_calm_words_about_children(message):
    from app import rules

    assert rules.CHILD_ABUSE not in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["car accident i am trapped inside", "accident ho gaya, main gaadi mein phasa hu"])
def test_trapped_after_an_accident(message):
    from app import rules

    assert "trapped or crushed" in rules.danger_signs(message)
