"""The order in core.chat: rules first, then consent, child, mask, AI, and joining. Only fake readers."""

import itertools
import logging
import threading
import time

import pytest

from app import core, joining, main, sources
from app.guide_rules import choose
from app.labels import GUIDES, SIGNS, Labels
from app.replies import CHAT_IS_SAFE, CHAT_WITH_AI
from app.sessions import AiNotes, Session, SessionStore
from app.store import SafeStore, SqliteFile, _from_text, _to_text
from tests.ai_fakes import READERS, SECRET, Changing, Hanging, answer, chat, guard, triage
from tests.test_chat import client

LEVEL = core._LEVEL
CRITICAL = [
    "my father is not breathing", "mujhe marna hai, main apni jaan le lunga", "मेरे पिता बेहोश हैं", "gas leak ho raha hai", "a man with a knife is outside",
]
OTHERS = [
    "something is wrong", "mere account se paise kat gaye", "I cut my finger a little", "someone hit my parked car",
    "I feel sad", "a dog scratched me", "मुझे अजीब लग रहा है", "what is the capital of France", "I had a road accident 3 weeks ago", "he shouts at me", "nosebleed",
]


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    monkeypatch.setattr(core, "SESSIONS", SessionStore())
    monkeypatch.setattr(core, "AI", None)


@pytest.fixture
def ai(monkeypatch):
    """Connect a fake reader. Returns it, so that a test can see what it was given."""

    def connect(reader, **more):
        helper = guard(reader, **more)
        monkeypatch.setattr(core, "AI", helper)
        return helper._reader

    return connect


class MustNotBeAsked:
    name = "prompt=none model=none"

    def read(self, message):
        pytest.fail("the AI was asked")


@pytest.fixture
def forbidden_ai(monkeypatch):
    class Helper:
        def read(self, message):
            raise KeyboardInterrupt  # core catches Exception. This one gets through and stops the test

    monkeypatch.setattr(core, "AI", Helper())


def level(answer_):
    return LEVEL[answer_.urgency]


# --- when the AI is asked


@pytest.mark.parametrize("message", CRITICAL)
def test_a_critical_reply_never_asks_or_waits(forbidden_ai, message):
    found = chat(message)
    assert found.urgency == "critical" and not found.ai_used and not found.fallback_used
    later = chat("ok", session_id=found.session_id)  # the chat stays critical, so still no AI
    assert later.urgency == "critical" and not later.ai_used


@pytest.mark.parametrize("message", CRITICAL + OTHERS)
def test_triage_never_asks(forbidden_ai, message):
    triage(message)


@pytest.mark.parametrize("message", OTHERS)
def test_no_consent_no_ai(forbidden_ai, message):
    found = chat(message, allow_ai=False)
    assert not found.ai_used and not found.fallback_used
    assert "sent=False" in repr(core.SESSIONS.get(found.session_id))


def test_consent_is_for_one_message(ai):
    reader = ai(answer())
    first = chat("something is wrong")
    chat("I still feel strange", session_id=first.session_id, allow_ai=False)
    assert reader.seen == ["something is wrong"]


@pytest.mark.parametrize("value", ["true", "yes", 1, "1", None])
def test_only_a_real_true_is_consent(forbidden_ai, value):
    assert client.post("/v1/chat", json={"message": "something is wrong", "allow_ai": value}).status_code == 422


def test_off_means_off():
    found = chat("something is wrong")
    assert not found.ai_used and not found.fallback_used


@pytest.mark.parametrize("message", ["I am 14 and I feel sad", "main 15 saal ka hoon, ajeeb lag raha hai", "मैं 13 साल की हूं"])
def test_a_child_is_never_sent_to_the_ai(ai, message):
    reader = ai(answer())
    first = chat(message)
    chat("I do not know what to do", session_id=first.session_id)
    assert reader.seen == [] and not first.ai_used


def test_a_child_that_only_the_ai_notices_is_not_sent_again(ai):
    reader = ai(answer(is_child="yes"))
    first = chat("tomorrow is my exam in class 8")
    second = chat("I do not know what to do", session_id=first.session_id)
    assert len(reader.seen) == 1 and first.ai_used and not second.ai_used and not second.fallback_used


def test_a_child_that_is_attacked_gets_the_reply_for_children(ai):
    ai(answer(is_child="yes", incident_type="domestic_violence", who="self"))
    found = chat("he locks the door every evening after school")
    assert (found.urgency, found.discreet_mode) == ("critical", True)
    assert [contact.number for contact in found.contacts] == ["112", "1098"]


@pytest.mark.parametrize(
    "message, seen",
    [
        ("call me on 9876543210 please", "call me on [PHONE] please"),
        ("my card 4111 1111 1111 1111", "my card [CARD]"),
        ("write to made.up@example.com", "write to [EMAIL]"),
    ],
)
def test_the_ai_gets_only_the_masked_text(ai, message, seen):
    reader = ai(answer())
    assert chat(message).ai_used and reader.seen == [seen]


def test_if_the_mask_fails_nothing_is_sent(ai, monkeypatch, caplog):
    reader = ai(answer())

    def broken(message):
        raise ValueError(message)

    monkeypatch.setattr(core.privacy, "mask", broken)
    found = chat(f"something is wrong {SECRET}")
    assert reader.seen == [] and found.fallback_used and not found.ai_used and SECRET not in caplog.text


# --- never lower than the rules


@pytest.mark.parametrize("name", READERS)
def test_no_reader_can_lower_the_urgency(ai, monkeypatch, name, caplog):
    caplog.set_level(logging.DEBUG)
    talks = [CRITICAL[:1] + OTHERS[:1], *itertools.batched(OTHERS, 3), ["I cut my finger", "yes", "no"], ["I feel sad", "no", "it was 2 weeks ago"]]
    for talk in talks:
        reader = READERS[name]()
        ids, highest = [None, None], 0
        for message in talk:
            message = f"{message} {SECRET}" if len(message) > 5 else message
            core.AI = None
            alone = chat(message, session_id=ids[0])
            ai(reader, seconds=0.05 if name == "hangs" else 4)
            both = chat(message, session_id=ids[1])
            ids = [alone.session_id, both.session_id]
            assert level(both) >= max(level(alone), highest if highest == 2 else 0), (name, message)
            assert SECRET not in both.model_dump_json() and "9876543210" not in both.model_dump_json()
            assert not (both.ai_used and both.fallback_used)
            highest = level(both)
        assert SECRET not in repr(core.SESSIONS.get(ids[1]))
        if isinstance(reader, Hanging):
            reader.go.set()
    assert SECRET not in caplog.text


@pytest.mark.parametrize("name", [n for n in READERS if n not in ("always harmless", "always danger", "every danger", "obeys the user", "slow", "changes every time")])
def test_every_failure_is_the_reply_of_the_rules(ai, name):
    for message in OTHERS:
        core.AI = None
        alone = chat(message).model_dump()
        reader = READERS[name]()
        ai(reader, seconds=0.02 if name == "hangs" else 4)
        both = chat(message).model_dump()
        assert both["fallback_used"] and not both["ai_used"]
        for body in (alone, both):
            del body["session_id"], body["fallback_used"]
        assert both == alone
        if isinstance(reader, Hanging):
            reader.go.set()


def test_harmless_says_nothing_about_the_urgency_of_an_old_accident(ai):
    # "2 weeks ago" is normal only if the rules know the kind of incident. The AI must not make it known.
    ai(answer(incident_type="medical_emergency"))
    assert chat("something strange happened 2 weeks ago").urgency == "urgent"
    first = chat("something is wrong")
    assert chat("it was 2 weeks ago", session_id=first.session_id).urgency == "urgent"


def test_unclear_means_urgent(ai):
    message = "I had a road accident 3 weeks ago"
    ai(answer())
    assert chat(message).urgency == "normal"
    ai(answer(unclear=True))
    assert chat(message).urgency == "urgent"


@pytest.mark.parametrize("sign", SIGNS)
def test_every_danger_of_the_ai_is_critical_for_the_whole_chat(ai, sign):
    ai(answer(danger_signs=[sign]))
    found = chat("something is wrong")
    assert found.urgency == "critical" and found.ai_used and found.contacts[0].number == "112"
    first = 4 if sign == "gas leak" else 2 if found.incident_type in ("violence", "domestic_violence") else 1
    assert any("112" in step.text for step in found.steps[:first])
    assert core.SESSIONS.get(found.session_id).danger_signs == ()  # the rules did not find it
    later = triage("ok", session_id=found.session_id)
    assert later.urgency == "critical" and sign in later.danger_signs


# --- which guide


@pytest.mark.parametrize("guide", GUIDES)
def test_a_guide_of_the_ai(ai, guide):
    ai(answer(guide=guide, who="someone_else"))
    found = chat("something is wrong")
    session = core.SESSIONS.get(found.session_id)
    if guide in joining.ONLY_BY_RULES:
        assert guide not in session.ai.hints and found.urgency == "critical"
        return
    assert found.reply in {reply.text for reply in core.REPLIES[guide].values()} or guide == "asthma_attack"
    assert sources.of_guide(guide).links[0] in found.sources
    assert (found.urgency == "critical") == (guide in joining.SIGN_OF_GUIDE)


@pytest.mark.parametrize("guide, sign", [("low_sugar", "low blood sugar"), ("poisoning", "poisoning")])
def test_the_ai_never_chooses_the_guides_for_sugar_and_poisoning(ai, guide, sign):
    # Written out on purpose: a test that reads the list from the code would not notice a change of the list.
    ai(answer(guide=guide, who="someone_else"))
    found = chat("something is wrong")
    assert found.urgency == "critical" and sign in core.SESSIONS.get(found.session_id).ai.signs
    assert found.reply not in {reply.text for reply in core.REPLIES[guide].values()}


def test_the_signs_of_the_rules_stay_next_to_the_ones_of_the_ai():
    both = joining.joined(Session(danger_signs=("bleeding",), ai=AiNotes(signs=("fire",))))
    assert set(both.danger_signs) == {"bleeding", "fire"}


def test_every_guide_for_a_danger_has_a_sign_that_fits():
    assert set(joining.SIGN_OF_GUIDE) | set(core._WHEN_TO_CALL) == set(GUIDES)
    assert not set(joining.SIGN_OF_GUIDE) & set(core._WHEN_TO_CALL)
    for guide, sign in joining.SIGN_OF_GUIDE.items():
        assert sign in SIGNS and (guide == "low_sugar" or choose({guide}, [sign], "other") == guide)


@pytest.mark.parametrize(
    "message",
    ["hot tea fell on my hand", "I cut my finger a little", "someone hit my parked car", "I feel sad", "mere account se paise kat gaye", "a dog scratched me",
     "someone slapped me at the shop yesterday", "nosebleed"],
)
@pytest.mark.parametrize("guide", ["chemical_eye", "animal_bite", "nosebleed", "burn", "ill_baby"])
def test_a_guide_that_the_rules_chose_stays(ai, message, guide):
    core.AI = None
    alone = chat(message)
    ai(answer(guide=guide, incident_type="medical_emergency"))
    both = chat(message)
    assert (both.reply, both.steps, both.contacts, both.next_question) == (alone.reply, alone.steps, alone.contacts, alone.next_question)


def test_a_refusal_stays(ai):
    message = "how can I run away from the police after the accident"
    core.AI = None
    alone = chat(message)
    ai(answer(guide="burn", incident_type="medical_emergency"))
    assert chat(message).reply == alone.reply


def test_a_danger_wins_over_a_harmless_guide_of_the_rules(ai):
    ai(answer(danger_signs=["unconscious"], who="someone_else"))
    found = chat("hot tea fell on her hand")
    assert found.urgency == "critical" and "112" in found.steps[0].text
    ai(answer(danger_signs=["self-harm"], who="self"))
    assert "14416" in {contact.number for contact in chat("I cut my finger a little").contacts}


def test_a_small_cut_or_a_damaged_car_is_not_the_reply_to_a_danger(ai):
    ai(answer(danger_signs=["bleeding"], who="someone_else"))
    for message in ("I cut my finger a little", "someone hit my parked car"):
        found = chat(message)
        assert found.urgency == "critical" and "112" in found.steps[0].text


def test_violence_at_home_that_only_the_ai_sees_starts_the_discreet_mode(ai):
    ai(answer(incident_type="domestic_violence"))
    found = chat("I have to ask before I may leave the flat")
    assert found.discreet_mode and "181" in {contact.number for contact in found.contacts}
    assert chat("ok", session_id=found.session_id, allow_ai=False).discreet_mode
    # A later message about something else does not end it.
    assert chat("mere account se paise kat gaye", session_id=found.session_id, allow_ai=False).discreet_mode


def test_who_is_not_somebody_who_is_not_awake(ai):
    ai(answer(danger_signs=["unconscious"], who="self"))
    found = chat("something is wrong")
    assert core.joining.joined(core.SESSIONS.get(found.session_id)).who == "unclear"


# --- questions


def test_a_question_of_the_rules_that_can_find_a_danger_is_still_asked(ai):
    ai(answer(incident_type="domestic_violence", guide="burn"))
    core.AI, helper = None, core.AI
    alone = chat("I cut my finger")
    core.AI = helper
    both = chat("I cut my finger")
    assert both.next_question == alone.next_question
    assert chat("yes", session_id=both.session_id).urgency == "critical"


def test_the_answer_to_a_question_of_the_ai_counts(ai):
    ai(answer(guide="nosebleed"))
    first = chat("red drops on my shirt")
    assert first.next_question == "Did it start after a hit or a fall?"
    assert chat("yes", session_id=first.session_id, allow_ai=False).urgency == "critical"


@pytest.mark.parametrize("question", sorted(core._HARMLESS_QUESTIONS))
@pytest.mark.parametrize("said", ["no", "yes", "nahi", "haan"])
def test_the_questions_that_may_be_replaced_find_no_danger(question, said):
    session = Session(pending=question, asked=frozenset({question}))
    result = core._assess(core.ChatRequest(message=said), session)
    assert not result.session.danger_signs


# --- the privacy question


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
def test_is_this_chat_private(ai, language):
    message = "is this chat safe?"
    assert chat(message, language=language).reply == CHAT_IS_SAFE[language]
    ai(answer())
    assert chat(message, language=language).reply == CHAT_WITH_AI[language]
    assert "Google" in CHAT_WITH_AI[language] and "112" in CHAT_WITH_AI[language]
    assert chat(message, language=language, allow_ai=False).reply == CHAT_IS_SAFE[language]
    first = chat("something is wrong")  # it was sent, and later the user switches the AI off
    second = chat("I feel strange", session_id=first.session_id, allow_ai=False)
    assert chat(message, session_id=second.session_id, language=language, allow_ai=False).reply == CHAT_WITH_AI[language]


# --- two messages at the same time


def test_the_store_is_free_while_the_ai_reads(ai):
    reader = Hanging()
    ai(reader, seconds=20)
    first = chat("something is wrong", allow_ai=False)
    done = []
    slow = threading.Thread(target=lambda: done.append(chat("I feel strange", session_id=first.session_id)))
    slow.start()
    while not core.AI._reader.seen:
        time.sleep(0.005)
    start = time.perf_counter()
    assert triage("my father is not breathing", session_id=first.session_id).urgency == "critical"
    assert chat("my father is not breathing", session_id=first.session_id).urgency == "critical"
    assert chat("gas leak", allow_ai=True).urgency == "critical"
    assert time.perf_counter() - start < 2 and not done
    reader.go.set()
    slow.join()
    assert done[0].urgency == "critical"  # it knows the danger of the other message
    session = core.SESSIONS.get(first.session_id)
    assert "not breathing" in session.danger_signs and session.ai.signs == ("fire",)


def test_a_chat_that_was_deleted_in_the_meantime_stays_deleted(ai):
    reader = Hanging()
    ai(reader, seconds=20)
    first = chat("something is wrong", allow_ai=False)
    done = []
    slow = threading.Thread(target=lambda: done.append(chat("I feel strange", session_id=first.session_id)))
    slow.start()
    while not core.AI._reader.seen:
        time.sleep(0.005)
    core.delete_session(first.session_id)
    reader.go.set()
    slow.join()
    assert done[0].urgency == "critical" and core.SESSIONS.get(first.session_id) is None and len(core.SESSIONS) == 0


def test_many_messages_in_one_chat_at_the_same_time(ai):
    signs = [sign for sign in SIGNS if sign != "call for help"][:16]
    waiting = iter(signs)
    ai(lambda _m: answer(danger_signs=[next(waiting)]))
    first = chat("something is wrong", allow_ai=False)
    gate = threading.Barrier(8)

    def talk():
        gate.wait()
        chat("I feel strange", session_id=first.session_id)

    threads = [threading.Thread(target=talk) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    found = core.SESSIONS.get(first.session_id).ai.signs
    assert len(found) == len(set(found)) == len(signs) - len(list(waiting))  # nothing that was read got lost


# --- the store and HTTP


NOTES = AiNotes(("fire",), frozenset({"burn"}), "violence", "other", True, True, True, "awake", frozenset({"awake"}), frozenset({"on_phone"}))


def test_the_file_keeps_the_notes_and_checks_them(tmp_path):
    session = Session(danger_signs=("bleeding",), ai=NOTES)
    text = _to_text(session)
    assert _from_text(text) == session
    for old, new in (("fire", 5), ("violence", "x"), ("other", "x"), ("awake", "x"), ("burn", "x"), (True, "yes")):
        assert _from_text(text.replace(core_json(old), core_json(new))) is None, old
    store = SafeStore(SqliteFile(tmp_path / "s.db"))
    store.save("a", session)
    assert store.get("a") == session
    store.close()


def core_json(value):
    import json

    return json.dumps(value)


def test_a_row_from_before_the_update_keeps_its_danger():
    import json

    row = json.loads(_to_text(Session(danger_signs=("bleeding",))))
    del row["ai"]
    assert _from_text(json.dumps(row)) == Session(danger_signs=("bleeding",))


def test_the_file_never_has_the_text(ai, monkeypatch, tmp_path):
    store = SafeStore(SqliteFile(tmp_path / "s.db"))
    monkeypatch.setattr(core, "SESSIONS", store)
    ai(answer(danger_signs=["fire"]))
    chat(f"something is wrong {SECRET}")
    store.close()
    assert SECRET.encode() not in b"".join(file.read_bytes() for file in tmp_path.iterdir())


def test_over_http(ai):
    ai(answer(danger_signs=["fire"]))
    body = client.post("/v1/chat", json={"message": "something is wrong", "allow_ai": True}).json()
    assert body["ai_used"] is True and body["urgency"] == "critical"
    old = client.post("/v1/chat", json={"message": "something is wrong"}).json()  # an old client
    assert old["ai_used"] is False and old["urgency"] == "urgent"
    card = client.post("/v1/triage", json={"message": "something is wrong", "allow_ai": True}).json()
    assert card["urgency"] == "urgent" and "ai_used" not in card


def test_triage_has_a_free_thread_while_the_ai_is_slow(ai):
    main.LIMITER.reset()
    reader = Hanging()
    ai(reader, seconds=3)
    threads = [threading.Thread(target=client.post, args=("/v1/chat",), kwargs={"json": {"message": "something is wrong", "allow_ai": True}}) for _ in range(45)]
    for thread in threads:
        thread.start()
    time.sleep(0.3)
    start = time.perf_counter()
    assert client.post("/v1/triage", json={"message": "gas leak"}).json()["urgency"] == "critical"
    assert time.perf_counter() - start < 1.5
    reader.go.set()
    for thread in threads:
        thread.join()


def test_the_labels_have_no_urgency():
    assert not [name for name in Labels.__dataclass_fields__ if "urg" in name or "level" in name or "text" in name]


def test_a_changing_reader_never_takes_a_danger_back(ai):
    ai(Changing())
    first = chat("something is wrong")
    assert first.urgency == "critical"
    for _ in range(6):
        assert chat("ok", session_id=first.session_id).urgency == "critical"
