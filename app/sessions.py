"""Session labels, and the store that keeps them in memory. Never store message text here.

Must not import FastAPI. These sessions are lost on restart and are not shared between processes. app/store.py
has the version with a database file.
"""

import time
from collections import OrderedDict
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from threading import RLock
from typing import Literal

from app.guide_rules import Hint
from app.people import Who
from app.questions import Question
from app.schemas import IncidentType, Language
from app.settings import Settings

MAX_SESSIONS = Settings().max_sessions
LIFETIME = 3600  # seconds after the last message
Support = Literal["", "emotional_support", "emotional_support_other", "sharing"]


@dataclass(frozen=True)
class AiNotes:
    """What only an AI found. It is kept apart, so that the labels of the rules stay as they would be without it."""

    signs: tuple[str, ...] = ()
    hints: frozenset[Hint] = frozenset()
    incident_type: IncidentType = "unknown"
    who: Who = "unclear"
    sent: bool = False  # a message of this chat may have been sent to an AI
    discreet: bool = False  # like Session.discreet, it never goes back
    child: bool = False  # the user seems to be under 18. Then no AI is asked any more
    pending: Question | None = None  # a question that was asked because of the AI
    asked: frozenset[Question] = frozenset()
    answered: frozenset[Question] = frozenset()


@dataclass(frozen=True)
class Session:
    incident_type: IncidentType = "unknown"
    danger_signs: tuple[str, ...] = ()  # any sign means the session is critical
    discreet: bool = False
    small_cut: bool = False
    stuck: bool = False  # something is stuck in the wound
    who: Who = "unclear"  # who needs help
    damage: bool = False  # only a vehicle is damaged, as far as we know
    support: Support = ""
    hints: frozenset[Hint] = frozenset()  # which first aid guide may fit
    pending: Question | None = None  # the last question that still has no clear answer
    asked: frozenset[Question] = frozenset()
    answered: frozenset[Question] = frozenset()
    language: Language | None = None  # of the last message that showed it clearly. Short replies keep it
    ai: AiNotes = AiNotes()
    # The newest incident, if it is another one than the first. It decides which steps are shown. The labels above are
    # always about the whole chat, with every danger. See app/second_incident.py.
    now: "Session | None" = None


class SessionStore:
    def __init__(
        self, clock: Callable[[], float] = time.monotonic, max_sessions: int = MAX_SESSIONS
    ) -> None:
        self._lock = RLock()
        self._clock = clock
        self._max_sessions = max_sessions
        self._items: OrderedDict[str, tuple[float, Session]] = OrderedDict()  # oldest first

    def __len__(self) -> int:
        self.purge()
        return len(self._items)

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """Hold this while reading, changing and saving a session."""
        with self._lock:
            yield

    def purge(self) -> None:
        """Delete expired sessions now."""
        with self._lock:
            self._drop_expired()

    def _drop_expired(self) -> None:
        now = self._clock()
        if self._items and next(reversed(self._items.values()))[0] > now:
            # The clock was set back. A session must still not live longer than its 60 minutes.
            for session_id, (changed, session) in self._items.items():
                self._items[session_id] = (min(changed, now), session)
        oldest_allowed = now - LIFETIME
        while self._items and next(iter(self._items.values()))[0] <= oldest_allowed:
            self._items.popitem(last=False)

    def get(self, session_id: str | None) -> Session | None:
        item = self.get_with_time(session_id) if session_id else None
        return item[1] if item else None

    def get_with_time(self, session_id: str) -> tuple[float, Session] | None:
        with self._lock:
            self._drop_expired()
            return self._items.get(session_id)

    def save(self, session_id: str, session: Session) -> None:
        with self._lock:
            self._drop_expired()
            self._items[session_id] = (self._clock(), session)
            self._items.move_to_end(session_id)
            while len(self._items) > self._max_sessions:
                self._items.popitem(last=False)

    def replace(self, session_id: str, session: Session) -> None:
        """Change the labels without giving the session more time."""
        with self._lock:
            if session_id in self._items:
                self._items[session_id] = (self._items[session_id][0], session)

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._items.pop(session_id, None)
