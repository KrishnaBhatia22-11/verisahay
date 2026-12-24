"""A short run of scripts/random_conversations.py, and proof that it notices broken code."""

import logging
from dataclasses import replace

import pytest

from app import core
from scripts.random_conversations import SECRET, run


def test_random_conversations():
    assert run(range(400)) == []


def test_random_conversations_with_a_fake_ai():
    assert run(range(400), with_ai=True) == []


def test_an_ai_that_lowers_the_urgency_is_noticed(monkeypatch):
    real = core.joining.with_labels
    monkeypatch.setattr(core.joining, "with_labels", lambda session, labels: replace(real(session, labels), ai=core.AiNotes()))
    monkeypatch.setattr(core, "_LEVEL", {"normal": 0, "urgent": 0, "critical": 0})
    real_result = core._result
    monkeypatch.setattr(core, "_result", lambda r, s, n: replace(real_result(r, s, n), urgency="normal") if s.ai.sent else real_result(r, s, n))
    assert any("lower than the rules alone" in found for found in run(range(60), with_ai=True))


def test_the_same_seed_gives_the_same_conversation(monkeypatch):
    seen = []
    real = core.chat
    monkeypatch.setattr(core, "chat", lambda request: seen.append(request.message) or real(request))
    run(range(5))
    first = list(seen)
    seen.clear()
    run(range(5))
    assert seen == first and len(first) > 10


def _forget_dangers(session):
    return replace(session, danger_signs=())


BREAKS = {
    "a danger is not critical": lambda m, real: m.setattr(core, "_with_question", lambda s, q: _forget_dangers(real(s, q))),
    "an answered question is asked again": lambda m, real: m.setattr(
        core, "_with_question", lambda s, q: replace(real(s, q), answered=frozenset())
    ),
    "discreet mode was lost": lambda m, real: m.setattr(
        core, "_with_question", lambda s, q: replace(real(s, q), discreet=False, incident_type="unknown")
    ),
}


@pytest.mark.parametrize("problem", BREAKS)
def test_broken_sessions_are_noticed(problem, monkeypatch):
    BREAKS[problem](monkeypatch, core._with_question)
    assert any(problem in found for found in run(range(150)))


def test_wrong_contacts_are_noticed(monkeypatch):
    real = core._contacts
    monkeypatch.setattr(core, "_contacts", lambda result: real(result)[::-1])
    assert any("112 is not the first contact" in found for found in run(range(60)))


def test_leaks_and_crashes_are_noticed(monkeypatch):
    real = core._reply_text
    with monkeypatch.context() as broken:
        broken.setattr(core, "_reply_text", lambda result: real(result) + SECRET)
        assert any("message text is in the reply" in found for found in run(range(10)))
    with monkeypatch.context() as broken:
        broken.setattr(core, "_reply_text", lambda result: 1 / 0)
        assert any("crash ZeroDivisionError" in found for found in run(range(10)))
    with monkeypatch.context() as broken:
        broken.setattr(core, "_reply_text", lambda result: logging.getLogger("verisahay").error("x") or real(result))
        assert "something was logged" in run(range(3))
