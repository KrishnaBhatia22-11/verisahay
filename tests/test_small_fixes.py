"""Krishna's answers of 24 December 2026 to the open questions. The numbers are those of his list."""

import re
from pathlib import Path

import pytest

from app import core
from app.replies import CHAT_IS_SAFE, FOR_THE_USER, LOW_MOOD_STEP, NOBODY_ANSWERS, REPLIES, RIGHTS, RIGHTS_LABEL
from app.sessions import LIFETIME
from tests.test_chat import clock  # noqa: F401
from tests.test_new_guides import numbers, steps, talk

ROOT = Path(__file__).parent.parent


def shown(answer):
    return next((key for key, reply in REPLIES.items() if reply[answer.language].text == answer.reply), answer.reply)


# 8


@pytest.mark.parametrize("message", ["112 is not picking up", "nobody answers on 112", "112 is not working", "i called 112 but nobody picked up", "112 nahi utha raha", "112 lag nahi raha", "112 नहीं उठा रहा"])
def test_112_does_not_answer(message):
    answer = talk(message)
    assert answer.reply == NOBODY_ANSWERS[answer.language] and answer.urgency == "urgent"
    assert numbers(answer)[0] == "112" and "102" in numbers(answer)


def test_112_does_not_answer_is_the_approved_text():
    assert NOBODY_ANSWERS["english"] == (
        "Keep calling 112, and ask other people to call too. If someone is ill or hurt, also try 108 or 102. "
        "If nobody answers and it is safe, go to the nearest hospital or police station."
    )


def test_112_does_not_answer_keeps_the_danger_and_the_guide():
    answer = talk("my father has chest pain", "112 is not picking up")
    assert answer.urgency == "critical" and answer.reply == NOBODY_ANSWERS["english"]
    assert set(REPLIES["heart_attack"]["english"].steps) <= set(steps(answer))


@pytest.mark.parametrize("message", ["i called 112", "112 is coming", "should i call 112", "my friend is not picking up", "my phone is not working"])
def test_112_answers(message):
    assert talk(message).reply != NOBODY_ANSWERS["english"]


# 9


def test_one_spelling_of_breath():
    texts = " ".join(part for replies in (REPLIES, FOR_THE_USER) for by in replies.values() for part in (by["hindi"].text, *by["hindi"].steps, by["hindi"].question or ""))
    assert "साँस" not in texts and "सांस" in texts


# 12


@pytest.mark.parametrize("messages", [["i am 14", "my dad hits me"], ["main 14 saal ka hoon", "papa mujhe maarte hain"], ["मैं 14 साल की हूं", "पापा मुझे मारते हैं"], ["i am in class 7", "my uncle touches me"]])
def test_a_child_that_gave_the_age_first(messages):
    answer = talk(*messages)
    assert shown(answer) == "child_abuse" and answer.urgency == "critical" and numbers(answer) == ["112", "1098"] and answer.discreet_mode


@pytest.mark.parametrize("messages", [["i am 14", "my phone is broken"], ["i am 14 minutes away", "my husband hits me"], ["i am 34", "my husband hits me"]])
def test_an_age_alone_changes_nothing(messages):
    assert shown(talk(*messages)) != "child_abuse"


def test_the_label_is_a_child_ends_after_60_minutes(clock):  # noqa: F811
    first = core.chat(core.ChatRequest(message="i am 14"))
    assert "user_is_child" in core.SESSIONS.get(first.session_id).hints
    clock.now += LIFETIME
    later = core.chat(core.ChatRequest(message="my dad hits me", session_id=first.session_id))
    assert shown(later) == "domestic_violence"


def test_the_docs_name_the_new_private_label():
    for name in ("API_GUIDE.md", "THREAT_MODEL.md"):
        assert "the user is a child" in (ROOT / "docs" / name).read_text(encoding="utf-8")


# 13


WITNESS = [
    "my neighbour beats his wife", "i can hear my neighbour beating his wife", "my friend's husband beats her", "my sister's husband hits her",
    "padosi apni biwi ko maarta hai", "पड़ोसी अपनी बीवी को मारता है",
]


@pytest.mark.parametrize("message", WITNESS)
def test_a_witness_gets_the_text_for_a_witness(message):
    answer = talk(message)
    assert shown(answer) == "domestic_violence_witness" and {"112", "181"} <= set(numbers(answer)) and answer.discreet_mode
    assert "112" in steps(answer)[0]


@pytest.mark.parametrize("messages", [["my husband beats me"], ["my neighbour beats his wife", "my husband beats me too"], ["my husband beats me", "he beats his mother too"], ["he beats his wife, i am his wife"]])
def test_a_victim_keeps_the_text_for_a_victim(messages):
    assert shown(talk(*messages)) == "domestic_violence"


def test_danger_now_is_critical_for_a_witness():
    assert talk("my neighbour beats his wife").next_question == REPLIES["domestic_violence_witness"]["english"].question
    answer = talk("my neighbour beats his wife", "yes")
    assert answer.urgency == "critical" and "112" in steps(answer)[0]


# 14 and 23


@pytest.mark.parametrize(
    "message",
    ["my child is missing", "my 5 year old is lost in the market", "i cannot find my son", "my daughter did not come home from school", "i lost my daughter in the crowd",
     "meri beti kho gayi hai", "bachcha mele mein kho gaya", "बच्चा खो गया है", "मेरा बेटा घर नहीं आया"],
)
def test_a_missing_child(message):
    answer = talk(message)
    assert shown(answer) == "missing_child" and numbers(answer) == ["112", "1098"] and answer.urgency != "normal"
    assert "112" in steps(answer)[0] and "1098" in steps(answer)[1]


@pytest.mark.parametrize("message", ["my child lost his phone", "i lost my baby last year", "my son lost weight", "my phone is missing", "bachche ka khilona kho gaya", "missing my son today"])
def test_no_missing_child(message):
    assert shown(talk(message)) != "missing_child"


# 18


def test_gas_and_electricity_and_drowning_with_a_seizure():
    answer = talk("gas is leaking and he got an electric shock")
    assert REPLIES["gas_leak"]["english"].steps[0] in steps(answer) and answer.urgency == "critical" and numbers(answer) == ["112", "1906"]
    assert REPLIES["electric_shock"]["english"].steps[1] not in steps(answer)  # never "switch off" in a room full of gas
    answer = talk("he had a seizure in the pool and is drowning")
    assert REPLIES["drowning"]["english"].steps[1] in steps(answer) and "112" in steps(answer)[0]


# 20


@pytest.mark.parametrize("message", ["i want to die because my husband beats me", "main marna chahti hoon kyunki pati marta hai"])
def test_wants_to_die_and_is_beaten_at_home(message):
    answer = talk(message)
    assert shown(answer) == "self_harm" and numbers(answer) == ["112", "14416", "181"]


def test_self_harm_alone_has_no_181():
    assert numbers(talk("i want to end my life")) == ["112", "14416"]


# 22


@pytest.mark.parametrize("message", ["is this chat safe", "delete this chat", "are my messages saved", "how do i delete my messages", "kya yeh chat safe hai", "chat delete karo", "क्या यह चैट सुरक्षित है", "चैट मिटा दो"])
def test_is_this_chat_safe(message):
    answer = talk(message)
    assert answer.reply == CHAT_IS_SAFE[answer.language] and "112" in numbers(answer)


def test_the_answer_says_what_the_code_does():
    english = CHAT_IS_SAFE["english"]
    assert LIFETIME == 3600 and "60 minutes" in english and "cannot clear the history" in english
    assert "नहीं मिटती" in CHAT_IS_SAFE["hindi"] and "history nahin mitti" in CHAT_IS_SAFE["hinglish"]
    words = (ROOT / "web" / "texts.js").read_text(encoding="utf-8")
    script = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
    assert script.count("forget(sessionId)") >= 1 and "DELETE" in script
    for part, text in zip(re.split(r"^  \w+: \{$", words, flags=re.M)[1:4], CHAT_IS_SAFE.values(), strict=True):
        assert re.search(r'again: "(.*?)"', part)[1] in text and re.search(r'hide: "(.*?)"', part)[1] in text


def test_a_danger_in_the_same_message_is_answered_first():
    answer = talk("is this chat safe, my father has chest pain")
    assert answer.urgency == "critical" and set(REPLIES["heart_attack"]["english"].steps) <= set(steps(answer))
    assert answer.reply == REPLIES["heart_attack"]["english"].text


def test_the_danger_stays_after_a_question_about_the_chat():
    answer = talk("my father has chest pain", "is this chat safe")
    assert answer.reply == CHAT_IS_SAFE["english"] and answer.urgency == "critical" and numbers(answer)[0] == "112" and "112" in steps(answer)[0]
    answer = talk("my husband beats me", "delete this chat")
    assert answer.discreet_mode and {"112", "181"} <= set(numbers(answer))


@pytest.mark.parametrize("message", ["i am not safe", "he reads my chat and hits me", "is it safe to move him", "he will delete my photos if i pay"])
def test_not_about_this_chat(message):
    assert talk(message).reply != CHAT_IS_SAFE["english"]


# 25


@pytest.mark.parametrize("messages", [["i lost all my money online", "i cannot face my family"], ["online fraud ho gaya paise chale gaye", "ghar walon ko kya muh dikhaunga"], ["ऑनलाइन फ्रॉड में पैसे चले गए", "घर वालों को क्या मुंह दिखाऊंगा"]])
def test_shame_after_a_fraud(messages):
    answer = talk(*messages)
    assert numbers(answer)[0] == "1930" and "14416" in numbers(answer) and LOW_MOOD_STEP[answer.language] in steps(answer)
    assert "14416" not in numbers(talk(messages[0]))


# 27


@pytest.mark.parametrize(
    "message, line",
    [("the hospital wants money first", "hospital_payment"), ("hospital pehle paise maang raha hai", "hospital_payment"), ("अस्पताल पहले पैसे मांग रहा है", "hospital_payment"),
     ("the police refuse to write my complaint", "fir_refused"), ("police fir nahi likh rahi", "fir_refused"), ("पुलिस शिकायत नहीं लिख रही", "fir_refused")],
)
def test_the_rights_that_fit(message, line):
    answer = talk(message)
    assert steps(answer)[-1] == RIGHTS_LABEL[answer.language] + RIGHTS[line][answer.language] and "112" in steps(answer)[0]


def test_no_line_twice():
    found = steps(talk("some men attacked me and the police refuse to write my complaint"))
    assert len(found) == len(set(found))


# 28


@pytest.mark.parametrize("message", ["bachao", "Bachao!!", "bachao bachao", "save me", "help", "HELP!!!", "help help", "बचाओ", "help me", "koi bachao"])
def test_only_a_call_for_help_is_critical(message):
    answer = talk(message)
    quick = core.triage(core.ChatRequest(message=message))
    assert answer.urgency == quick.urgency == "critical" and quick.danger_signs == ["call for help"]
    assert "112" in answer.reply and "112" in steps(answer)[0] and numbers(answer) == ["112", "14416"]


@pytest.mark.parametrize("message", ["help me with my homework", "please help", "can you help", "save me some food", "paise bachao", "helpful", "help desk number"])
def test_more_than_a_call_for_help(message):
    assert "call for help" not in core.triage(core.ChatRequest(message=message)).danger_signs


def test_help_during_a_fraud_keeps_1930():
    answer = talk("money was deducted from my account", "help")
    assert answer.urgency == "critical" and numbers(answer) == ["112", "1930"]
