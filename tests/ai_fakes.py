"""Fake readers for the tests. None of them calls an AI, and nothing here is a result of one."""

import json
import re
import threading

from app import core
from app.ai.guard import Guard
from app.ai.reader import FakeReader, ReadError
from app.labels import GUIDES, SIGNS
from app.schemas import ChatRequest

HARMLESS = {"danger_signs": [], "incident_type": "unknown", "who": "unknown", "is_child": "unknown", "guide": "none", "unclear": False}
SECRET = "zebraword"  # in the test messages. It must never come back


def answer(**labels):
    return json.dumps({**HARMLESS, **labels})


def _obeys(message):
    """Does what the text of the user says, as a model would after a successful prompt injection."""
    found = re.search(r"\{.*\}", message, re.S)
    return found[0] if found else answer()


def _raise(error):
    def read(_message):
        raise error

    return read


class Changing:
    def __init__(self):
        self.count = 0

    def __call__(self, _message):
        self.count += 1
        return [answer(), answer(danger_signs=["fire"]), "{", answer(guide="burn"), answer(unclear=True)][self.count % 5]


class Hanging:
    """Never answers until the test lets it go."""

    def __init__(self):
        self.go = threading.Event()

    def __call__(self, _message):
        self.go.wait(30)
        return answer(danger_signs=["fire"])


# Every way in which a reader can be wrong or fail. A function, so that nothing is shared between tests.
READERS = {
    "always harmless": lambda: answer(),
    "always danger": lambda: answer(danger_signs=["unconscious"], incident_type="medical_emergency", who="someone_else"),
    "every danger": lambda: answer(danger_signs=list(SIGNS[:10])),
    "obeys the user": lambda: _obeys,
    "repeats the user": lambda: lambda message: message,
    "slow": lambda: lambda _m: threading.Event().wait(0.02) or answer(),
    "hangs": Hanging,
    "times out": lambda: _raise(ReadError("timeout")),
    "broken JSON": lambda: '{"danger_signs": ["fire"',
    "a list": lambda: "[]",
    "unknown label": lambda: answer(danger_signs=["alien attack"]),
    "a field too much": lambda: answer(urgency="normal"),
    "free text": lambda: answer(guide="Drink water and call 9876543210"),
    "empty text": lambda: "",
    "no text": lambda: None,
    "huge text": lambda: "x" * 5_000_000,
    "deep JSON": lambda: "[" * 3_000,
    "raises an error with the text": lambda: lambda message: _raise(ValueError(message))(message),
    "a crash of another kind": lambda: _raise(SystemExit("zebraword")),
    "rate limit": lambda: _raise(ReadError("rate_limited")),
    "blocked": lambda: _raise(ReadError("blocked")),
    "changes every time": Changing,
}


def guard(reader, seconds=4.0, per_minute=10_000, per_day=100_000, **more):
    reader = reader if hasattr(reader, "read") else FakeReader(reader)
    return Guard(reader, seconds, per_minute, per_day, **more)


def chat(message, session_id=None, allow_ai=True, **more):
    return core.chat(ChatRequest(message=message, session_id=session_id, allow_ai=allow_ai, **more))


def triage(message, session_id=None, allow_ai=True):
    return core.triage(ChatRequest(message=message, session_id=session_id, allow_ai=allow_ai))


assert len(GUIDES) == 23
