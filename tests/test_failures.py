"""Cause every failure we can. The user must get the 112 reply or the documented error, never a trace."""

import inspect
import json
import logging
import os
import subprocess
import sys
import threading
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import core, feelings, guide_rules, main, people, questions, rules, settings, sessions, sources, text, vehicles
from app.sessions import LIFETIME, SessionStore
from tests.test_chat import chat, client, clock  # noqa: F401

ROOT = Path(__file__).parent.parent
SECRET = "zebraword"
MODULES = [core, feelings, guide_rules, people, questions, rules, sources, text, vehicles]
FUNCTIONS = [
    (module, name)
    for module in MODULES
    for name, value in vars(module).items()
    if inspect.isfunction(value) and value.__module__ == module.__name__
    # These build the error itself: see test_an_error_while_building_an_error.
    and name not in ("error_for_status", "_error")
]
quiet = TestClient(main.app, raise_server_exceptions=False)


@pytest.fixture(scope="module", autouse=True)
def open_quiet_client():
    with quiet:  # see tests/conftest.py
        yield
MESSAGES = [
    f"my father has chest pain {SECRET}", f"I cut my finger {SECRET}", f"I feel lonely {SECRET}",
    f"my husband beats me {SECRET}", f"someone hit my parked car {SECRET}", f"I want to kill my neighbour {SECRET}",
]


def break_function(monkeypatch, module, name):
    def broken(*args, **kwargs):
        raise RuntimeError(SECRET, args)

    # Other modules may have imported the function under its own name.
    original = getattr(module, name)
    for other in [*MODULES, main]:
        for key, value in list(vars(other).items()):
            if value is original:
                monkeypatch.setattr(other, key, broken)


def is_help_or_documented_error(response):
    assert "Traceback" not in response.text and SECRET not in response.text and "RuntimeError" not in response.text
    if response.status_code == 200:
        body = response.json()
        assert "112" in json.dumps(body)
        return
    assert response.status_code == 500
    error = response.json()["error"]
    assert set(error) == {"code", "message", "trace_id"}
    assert error["code"] == "server_error" and "112" in error["message"]


@pytest.mark.parametrize("module, name", FUNCTIONS, ids=lambda value: getattr(value, "__name__", value))
def test_an_error_in_any_function(module, name, monkeypatch, caplog, capfd):
    break_function(monkeypatch, module, name)
    with caplog.at_level(logging.DEBUG):
        for message in MESSAGES:
            is_help_or_documented_error(quiet.post("/v1/chat", json={"message": message}))
            is_help_or_documented_error(quiet.post("/v1/triage", json={"message": message}))
        bad = quiet.post("/v1/chat", json={"message": ""})
        assert bad.status_code in (422, 500) and "Traceback" not in bad.text
    out, err = capfd.readouterr()
    assert SECRET not in caplog.text + out + err


def test_an_error_while_building_an_error(monkeypatch):
    break_function(monkeypatch, core, "error_for_status")
    response = quiet.get("/nothing")
    assert response.status_code == 500
    assert SECRET not in response.text and "Traceback" not in response.text


def test_after_a_crash_the_next_request_works(monkeypatch):
    with monkeypatch.context() as broken:
        break_function(broken, core, "_assess")
        assert quiet.post("/v1/chat", json={"message": "hello"}).status_code == 500
    assert chat("my father has chest pain")["urgency"] == "critical"


# --- sessions


class BrokenStore(SessionStore):
    def __init__(self, broken):
        super().__init__()
        self.broken = broken

    def _check(self, name):
        if name in self.broken:
            raise OSError(SECRET)

    def get(self, session_id):
        self._check("get")
        return super().get(session_id)

    def save(self, session_id, session):
        self._check("save")
        super().save(session_id, session)

    def purge(self):
        self._check("purge")
        super().purge()


@pytest.mark.parametrize("broken", [{"get"}, {"save"}, {"get", "save"}])
def test_a_store_that_raises_does_not_stop_help(broken, monkeypatch):
    monkeypatch.setattr(core, "SESSIONS", BrokenStore(broken))
    for path in ("/v1/chat", "/v1/triage"):
        response = client.post(path, json={"message": "my father has chest pain", "session_id": "x"})
        assert response.status_code == 200
        assert response.json()["urgency"] == "critical"


def test_the_cleanup_goes_on_after_an_error(monkeypatch):
    calls = threading.Semaphore(0)

    class Store(BrokenStore):
        def purge(self):
            calls.release()
            super().purge()

    monkeypatch.setattr(core, "SESSIONS", Store({"purge"}))
    monkeypatch.setattr(main, "PURGE_SECONDS", 0.01)
    with TestClient(main.app):
        assert all(calls.acquire(timeout=5) for _ in range(3))


def test_a_full_store_still_helps_everybody(monkeypatch):
    monkeypatch.setattr(core, "SESSIONS", SessionStore(max_sessions=10))
    first = chat("my father has chest pain")
    for _ in range(20):
        assert chat("my father has chest pain")["urgency"] == "critical"
    again = chat("he has chest pain", session_id=first["session_id"])  # it was dropped
    assert again["urgency"] == "critical" and again["session_id"] != first["session_id"]


# --- clocks


@pytest.mark.parametrize("jump", [-10**9, -LIFETIME, LIFETIME * 2, 10**9])
def test_a_clock_that_jumps(clock, jump):  # noqa: F811
    clock.now = 10**9
    first = chat("my father has chest pain")
    clock.now += jump
    again = chat("he has chest pain", session_id=first["session_id"])
    assert again["urgency"] == "critical"


@pytest.mark.parametrize("today", [date.min, date(1970, 1, 1), date.max])
def test_a_strange_date(monkeypatch, today):
    from dataclasses import replace

    monkeypatch.setattr(core, "_today", lambda: today)
    monkeypatch.setattr(core, "SETTINGS", replace(core.SETTINGS, require_review=True))
    assert chat("my father has chest pain")["contacts"][0]["number"] == "112"


# --- settings


BAD_SETTINGS = {
    "ALLOWED_ORIGINS": "*, zebra-key", "REQUIRE_REVIEW": "zebra-key", "MAX_BODY_BYTES": "zebra-key", "MAX_SESSIONS": "-1",
    "MAX_STATE_LENGTH": "1e9", "REQUESTS_PER_MINUTE": "0", "SESSION_DB": "Z:/no/such/zebra-key/x.db",
}


def test_all_settings_wrong_at_the_same_time():
    code = """
from fastapi.testclient import TestClient
from app.main import app
with TestClient(app) as client:
    first = client.post("/v1/chat", json={"message": "my father has chest pain"}).json()
    again = client.post("/v1/chat", json={"message": "ok", "session_id": first["session_id"]}).json()
    evil = client.get("/v1/health", headers={"Origin": "https://evil.example"})
print(first["urgency"], again["urgency"], first["contacts"][0]["number"], "access-control-allow-origin" in evil.headers)
"""
    done = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env={**os.environ, **BAD_SETTINGS}, capture_output=True, text=True, timeout=60
    )
    assert done.stdout.split() == ["critical", "critical", "112", "False"], done.stderr
    assert "zebra-key" not in done.stderr and "Traceback" not in done.stderr
    for name in set(BAD_SETTINGS) - {"SESSION_DB"}:
        assert name in done.stderr  # the name is reported, not the value
    assert "store=memory" in done.stderr


def test_wrong_origins_fall_back_to_the_local_ones():
    assert main.origins_or_default("*") == (main.DEFAULT_ORIGINS, ["ALLOWED_ORIGINS"])
    assert main.origins_or_default("https://a.example") == (["https://a.example"], [])


def test_settings_never_raise():
    for value in ("\x00", "९", "²", " ", "9" * 5000, "None"):
        settings.load({name: value for name in BAD_SETTINGS})


def test_sessions_module_has_no_other_store_in_use():
    assert isinstance(core.SESSIONS, sessions.SessionStore)
