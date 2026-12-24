"""A short reply without a clear language keeps the language of the chat. The texts here are made up."""

import pytest

from app import core
from app.rules import detect_language, language_is_clear
from app.sessions import AiNotes, Session
from tests.test_chat import chat, client, triage

START = {
    "english": "my father has chest pain and he is sweating",
    "hindi": "मेरे खाते से पैसे कट गए",
    "hinglish": "mere account se paise kat gaye",
}
SHORT = ["aaj", "ok", "2", "5 din", "kal", "10 baje", "subah 10 baje", "kal raat 10 baje", "yes", "5000", "paytm", "👍", "ek ghanta", "..."]


@pytest.mark.parametrize("language", START)
@pytest.mark.parametrize("reply", SHORT)
def test_a_short_reply_keeps_the_language(language, reply):
    first = chat(START[language])
    assert first["language"] == language
    quick = triage(reply, session_id=first["session_id"])
    found = chat(reply, session_id=first["session_id"])
    assert quick["language"] == found["language"] == language
    again = chat(reply, session_id=first["session_id"])  # also the next one
    assert again["language"] == language


def test_the_example_of_the_fraud_chat():
    first = chat("mere account se paise kat gaye")
    assert first["next_question"] == "Aapke account se paise kab nikle?"
    later = chat("aaj", session_id=first["session_id"])
    assert later["language"] == "hinglish" and "Is app ne" in later["notice"]


@pytest.mark.parametrize("reply", ["haan", "nahi", "abhi", "2 din pehle"])
def test_a_short_answer_in_latin_letters_keeps_a_hindi_chat(reply):
    assert chat(reply, session_id=chat(START["hindi"])["session_id"])["language"] == "hindi"


@pytest.mark.parametrize(
    "start, message, language",
    [
        ("hinglish", "he is not breathing", "english"),
        ("hinglish", "I am scared", "english"),
        ("hinglish", "chest is burning", "english"),
        ("hinglish", "please help", "english"),
        ("hinglish", "yesterday evening", "english"),
        ("hindi", "2 days ago", "english"),
        ("hinglish", "somebody took money out of two different accounts", "english"),
        ("hindi", "my father fell down the stairs", "english"),
        ("hindi", "mujhe madad chahiye", "hinglish"),
        ("hindi", "khoon beh raha hai", "hinglish"),
        ("english", "nahi", "hinglish"),
        ("english", "papa ko chakkar aa raha hai", "hinglish"),
        ("english", "कल", "hindi"),
        ("hinglish", "कल", "hindi"),
    ],
)
def test_a_clear_message_still_switches_and_stays(start, message, language):
    session = chat(START[start])["session_id"]
    assert triage(message, session_id=session)["language"] == language
    assert chat(message, session_id=session)["language"] == language
    assert chat("ok", session_id=session)["language"] == language


@pytest.mark.parametrize("button", START)
def test_the_language_button_wins_and_is_kept(button):
    session = chat(START["hinglish"])["session_id"]
    assert chat("mere paise gaye", session_id=session, language=button)["language"] == button
    assert chat("5 din", session_id=session)["language"] == button


def test_an_unclear_first_message_does_not_fix_the_language():
    first = chat("accident")
    assert first["language"] == "english"  # as before
    assert chat("haan", session_id=first["session_id"])["language"] == "hinglish"


@pytest.mark.parametrize("message", ["", "  ", "?", "👍", "ok ok", "5"])
def test_nothing_to_read_is_unclear(message):
    assert not language_is_clear(message, detect_language(message))


def test_a_new_chat_without_a_session_is_as_before():
    assert [chat(message)["language"] for message in ("aaj", "ok", "haan", "कल")] == ["english", "english", "hinglish", "hindi"]


def test_the_language_changes_nothing_but_the_language():
    for reply in [*SHORT, "not breathing", "khoon", "bleeding"]:
        ways = []
        for language in (None, "hinglish"):
            kept = Session(incident_type="cyber_fraud", pending="money_time", asked=frozenset({"money_time"}), language=language)
            result = core._assess(core.ChatRequest(message=reply), kept)
            ways.append((result.urgency, result.stage, result.reply_key, core.replace(result.session, language=None), result.new_signs))
        assert ways[0] == ways[1]
        fresh = [core._assess(core.ChatRequest(message=reply), Session(language=language)) for language in (None, "hindi")]
        assert fresh[0].urgency == fresh[1].urgency and fresh[0].reply_key == fresh[1].reply_key


def test_only_the_name_of_the_language_is_kept():
    first = chat(START["hinglish"])
    chat("zebraword", session_id=first["session_id"])
    kept = core.SESSIONS.get(first["session_id"])
    assert kept.language == "hinglish" and "zebraword" not in repr(kept)
    assert kept.ai == AiNotes()
    assert client.delete(f"/v1/sessions/{first['session_id']}").status_code == 204
