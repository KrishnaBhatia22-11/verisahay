"""The incident record in SQLite, and what happens when the database does not work."""

import json
import logging
import multiprocessing
import sqlite3
import threading
from dataclasses import replace
from pathlib import Path

import pytest

from app import core
from app.sessions import LIFETIME, Session, SessionStore
from app.store import RETRY_SECONDS, SafeStore, SqliteFile, key_of, open_store
from tests.test_chat import chat, client, triage

TALKS = json.loads(Path(__file__).with_name("conversations.json").read_text(encoding="utf-8"))
CRITICAL = Session(incident_type="medical_emergency", danger_signs=("bleeding",), who="other")


class Time:
    now = 1_000_000.0

    def __call__(self):
        return self.now


@pytest.fixture
def time():
    return Time()


@pytest.fixture
def path(tmp_path):
    return tmp_path / "sessions.db"


@pytest.fixture
def make(path, time):
    opened = []

    def make_store(**extra):
        store = SafeStore(SqliteFile(path, busy_seconds=0.05), clock=time, retry_clock=time, **extra)
        opened.append(store)
        return store

    yield make_store
    for store in opened:
        store.close()


@pytest.fixture
def in_app(make, monkeypatch):
    monkeypatch.setattr(core, "SESSIONS", make())
    return core.SESSIONS


@pytest.fixture(params=["memory", "sqlite"])
def any_store(request, make, time):
    return SessionStore(clock=time) if request.param == "memory" else make()


# --- both versions behave the same


def test_every_label_survives(any_store):
    full = Session(
        incident_type="road_accident", danger_signs=("bleeding", "not safe"), discreet=True, small_cut=True, stuck=True,
        who="self", damage=True, support="sharing", pending="awake", asked=frozenset({"awake", "company"}),
        answered=frozenset({"company"}),
    )
    any_store.save("a", full)
    any_store.save("b", Session())
    assert (any_store.get("a"), any_store.get("b"), any_store.get("c"), any_store.get(None)) == (full, Session(), None, None)


def test_a_session_ends_60_minutes_after_the_last_message(any_store, time):
    any_store.save("a", CRITICAL)
    time.now += LIFETIME - 1
    assert any_store.get("a") == CRITICAL
    any_store.save("a", CRITICAL)
    time.now += LIFETIME
    assert any_store.get("a") is None
    assert len(any_store) == 0


def test_delete(any_store):
    any_store.save("a", CRITICAL)
    any_store.delete("a")
    any_store.delete("never existed")
    assert any_store.get("a") is None and len(any_store) == 0


def test_the_oldest_session_goes_first(make, time):
    for store in (SessionStore(clock=time, max_sessions=3), make(max_sessions=3)):
        for name in "abcd":
            time.now += 1
            store.save(name, CRITICAL)
        assert [store.get(name) is not None for name in "abcd"] == [False, True, True, True]


def test_an_error_inside_a_change_is_passed_on(any_store):
    with pytest.raises(RuntimeError), any_store.transaction():
        raise RuntimeError
    any_store.save("a", CRITICAL)
    assert any_store.get("a") == CRITICAL


def test_a_clock_that_goes_back_does_not_keep_a_session_for_longer(any_store, time):
    any_store.save("a", CRITICAL)
    time.now -= 100_000
    assert any_store.get("a") == CRITICAL
    time.now += LIFETIME + 1
    assert any_store.get("a") is None


# --- the file


def test_a_restart_keeps_the_session(make):
    make().save("a", CRITICAL)
    assert make().get("a") == CRITICAL


def test_the_file_has_no_id_and_no_message(in_app, path):
    secrets = ["zebraword", "ज़ेब्रा", "9876543210"]
    body = chat("my father has chest pain zebraword ज़ेब्रा 9876543210")
    for message in ("zebraword yes", "I want to share something zebraword", "I cut my finger zebraword"):
        chat(message, session_id=body["session_id"])
    triage("zebraword help", session_id=body["session_id"])
    in_app.close()
    everything = b"".join(file.read_bytes() for file in path.parent.iterdir())
    assert b"medical_emergency" in everything
    for text in [*secrets, body["session_id"]]:
        assert text.encode() not in everything
        assert text.encode("utf-16-le") not in everything
    assert key_of(body["session_id"]).encode() in everything


@pytest.mark.parametrize("how", ["delete", "expire", "purge"])
def test_a_deleted_row_is_really_gone_from_the_file(make, path, time, how):
    store = make()
    store.save("a", CRITICAL)
    if how == "delete":
        store.delete("a")
    else:
        time.now += LIFETIME + 1
        store.purge() if how == "purge" else store.get("other")
    store.close()
    content = b"".join(file.read_bytes() for file in path.parent.iterdir())
    assert key_of("a").encode() not in content
    assert b"bleeding" not in content


@pytest.mark.parametrize("talk", TALKS, ids=lambda talk: talk["topic"])
def test_conversations_give_the_same_answers(talk, in_app, make, monkeypatch, time):
    answers = []
    for store in (in_app, SessionStore(clock=time)):
        monkeypatch.setattr(core, "SESSIONS", store)
        session, found = None, []
        for turn in talk["messages"]:
            if turn.get("wait"):
                time.now += LIFETIME + 1
                continue
            body = chat(turn["message"], session_id=session)
            session = body.pop("session_id")
            found.append(body)
        answers.append(found)
    assert answers[0] == answers[1]


def _add_signs(path, name, count):
    store = SafeStore(SqliteFile(path, busy_seconds=20))
    for number in range(count):
        with store.transaction():
            before = store.get("shared") or Session()
            store.save("shared", Session(danger_signs=(*before.danger_signs, f"{name}{number}")))
    store.close()


def test_two_threads_and_two_processes_lose_nothing(make, path):
    make().save("shared", Session())
    workers = [threading.Thread(target=_add_signs, args=(path, name, 15)) for name in "ab"]
    workers += [multiprocessing.get_context("spawn").Process(target=_add_signs, args=(path, name, 15)) for name in "cd"]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(60)
    assert len(set(make().get("shared").danger_signs)) == 60


# --- when the database does not work


def broken(path, how):
    """Break the database file. Returns something to close afterwards."""
    if how == "locked":
        other = sqlite3.connect(path, isolation_level=None)
        other.execute("BEGIN EXCLUSIVE")
        return other
    if how == "damaged":
        path.write_bytes(b"this is not a database" * 500)
    if how == "folder":
        path.mkdir()
    if how == "newer version":
        other = sqlite3.connect(path)
        other.execute("PRAGMA user_version = 99")
        other.commit()
        return other
    if how == "other table":
        other = sqlite3.connect(path)
        other.execute("CREATE TABLE sessions (something INTEGER)")
        other.commit()
        return other
    return None


@pytest.mark.parametrize("how", ["locked", "damaged", "folder", "newer version", "other table"])
def test_help_still_works_when_the_database_is_broken_from_the_start(make, path, how, monkeypatch, caplog):
    other = broken(path, how)
    try:
        monkeypatch.setattr(core, "SESSIONS", make())
        first = chat("my father is not breathing zebraword")
        again = chat("ok", session_id=first["session_id"])
        assert (first["urgency"], again["urgency"]) == ("critical", "critical")
        assert again["session_id"] == first["session_id"]
        assert client.delete(f"/v1/sessions/{first['session_id']}").status_code == 204
        assert chat("ok", session_id=first["session_id"])["session_id"] != first["session_id"]
        assert "zebraword" not in caplog.text and first["session_id"] not in caplog.text
    finally:
        if other:
            other.close()


def test_a_wrong_path_uses_memory(tmp_path, monkeypatch):
    monkeypatch.setattr(core, "SESSIONS", open_store(str(tmp_path / "no" / "such" / "folder" / "x.db"), 1000))
    first = chat("my father is not breathing")
    assert chat("ok", session_id=first["session_id"])["urgency"] == "critical"


def test_a_danger_is_kept_when_the_database_breaks_later_and_comes_back(make, path, time, caplog):
    store = make()
    store.save("a", CRITICAL)
    other = broken(path, "locked")
    with caplog.at_level(logging.WARNING, logger="verisahay"):
        assert store.get("a") == CRITICAL  # from the copy in memory
        store.save("b", CRITICAL)
        store.save("a", Session(danger_signs=("fire",)))
    assert caplog.text.count("store=memory") == 1  # not one line for every request
    other.close()
    time.now += RETRY_SECONDS + 1
    assert set(store.get("a").danger_signs) == {"fire", "bleeding"}  # nothing is lost
    store.save("a", store.get("a"))
    store.save("b", store.get("b"))
    assert make().get("b") == CRITICAL  # it is in the file again


def test_a_break_of_the_database_gives_a_session_no_extra_time(make, path, time):
    store = make()
    other = broken(path, "locked")
    store.save("a", CRITICAL)
    other.close()
    time.now += 1800
    store.purge()  # the file works again, and the session is written to it
    other = broken(path, "locked")
    time.now += 1700
    assert store.get("a") == CRITICAL
    time.now += 200  # 61 minutes after the last message
    assert store.get("a") is None
    other.close()


def test_a_session_deleted_by_another_process_does_not_come_back(make, path):
    store = make()
    store.save("a", CRITICAL)
    make().delete("a")
    assert store.get("a") is None
    other = broken(path, "locked")
    assert store.get("a") is None
    other.close()


def test_delete_while_the_database_is_locked_happens_later(make, path, time):
    store = make()
    store.save("a", CRITICAL)
    other = broken(path, "locked")
    store.delete("a")
    assert store.get("a") is None
    other.close()
    assert store.get("a") is None
    time.now += RETRY_SECONDS + 1
    store.purge()
    assert store.get("a") is None and make().get("a") is None


def test_a_locked_database_does_not_slow_down_every_request(make, path):
    import time as real

    store = make()
    other = broken(path, "locked")
    start = real.perf_counter()
    for number in range(50):
        store.save(str(number), CRITICAL)
    assert real.perf_counter() - start < 2
    other.close()


@pytest.mark.parametrize("labels", ["", "{", "[]", "null", '{"danger_signs": 5}', '{"who": "zebra"}', '{"asked": ["zebra"]}'])
def test_an_unreadable_row_is_not_used(make, path, labels):
    store = make()
    store.save("a", CRITICAL)
    store.close()
    with sqlite3.connect(path) as other:
        other.execute("UPDATE sessions SET labels = ?", (labels,))
    other.close()
    assert make().get("a") is None


def test_memory_is_the_default():
    assert isinstance(open_store("", 1000), SessionStore)


def test_the_database_file_is_ignored_by_git():
    rules = (Path(__file__).parent.parent / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert {"*.db", "*.db-*"} <= set(rules)


def test_the_app_deletes_expired_sessions_without_any_request(monkeypatch):
    from fastapi.testclient import TestClient

    from app import main

    purged = threading.Event()

    class Store(SessionStore):
        def purge(self):
            super().purge()
            purged.set()

    monkeypatch.setattr(core, "SESSIONS", Store())
    monkeypatch.setattr(main, "PURGE_SECONDS", 0.01)
    with TestClient(main.app):
        assert purged.wait(5)


@pytest.mark.parametrize("path", ["\x00", "x" * 5000, "file:nowhere?mode=ro"])
def test_strange_paths_use_memory(path, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    store = open_store(path, 1000)
    store.save("a", CRITICAL)
    assert store.get("a") == CRITICAL
    if isinstance(store, SafeStore):
        store.close()


@pytest.mark.parametrize(
    "change",
    [
        {"support": "zebra"}, {"small_cut": "x"}, {"stuck": 3}, {"discreet": None}, {"damage": []},
        {"danger_signs": "abc"}, {"danger_signs": {"a": 1}}, {"danger_signs": None}, {"incident_type": []},
    ],
)
def test_a_row_with_a_strange_value_is_not_used(make, path, change):
    # Found in review: an unknown "support" made every message of that session fail.
    store = make()
    store.save("a", Session(support="sharing"))
    with sqlite3.connect(path) as file:
        labels = json.loads(file.execute("SELECT labels FROM sessions").fetchone()[0])
        file.execute("UPDATE sessions SET labels = ?", (json.dumps({**labels, **change}),))
    file.close()
    assert store.get("a") is None


def test_the_language_of_a_chat_survives_a_restart_and_old_rows_still_work(tmp_path):
    from app import store as module

    text = module._to_text(replace(CRITICAL, language="hinglish"))
    assert module._from_text(text) == replace(CRITICAL, language="hinglish")
    old = {name: value for name, value in json.loads(text).items() if name != "language"}
    assert module._from_text(json.dumps(old)) == CRITICAL  # a row from before this field keeps its danger
    assert module._from_text(text.replace("hinglish", "klingon")) is None
    assert module._joined(replace(CRITICAL, language="hindi"), CRITICAL).language == "hindi"
