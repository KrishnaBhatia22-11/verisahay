"""Session labels, kept in memory only. Never store message text here.

Must not import FastAPI. Sessions are lost on restart and are not shared between processes.
"""

import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from threading import RLock

from app.schemas import IncidentType

MAX_SESSIONS = 1000
LIFETIME = 3600  # seconds after the last message


@dataclass(frozen=True)
class Session:
    incident_type: IncidentType = "unknown"
    danger_signs: tuple[str, ...] = ()  # any sign means the session is critical
    discreet: bool = False
    small_cut: bool = False
    stuck: bool = False  # something is stuck in the wound


class SessionStore:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self.lock = RLock()  # hold it while reading, changing and saving a session
        self._clock = clock
        self._items: OrderedDict[str, tuple[float, Session]] = OrderedDict()  # oldest first

    def __len__(self) -> int:
        return len(self._items)

    def _drop_expired(self) -> None:
        oldest_allowed = self._clock() - LIFETIME
        while self._items and next(iter(self._items.values()))[0] <= oldest_allowed:
            self._items.popitem(last=False)

    def get(self, session_id: str | None) -> Session | None:
        with self.lock:
            self._drop_expired()
            item = self._items.get(session_id) if session_id else None
            return item[1] if item else None

    def save(self, session_id: str, session: Session) -> None:
        with self.lock:
            self._drop_expired()
            self._items[session_id] = (self._clock(), session)
            self._items.move_to_end(session_id)
            while len(self._items) > MAX_SESSIONS:
                self._items.popitem(last=False)

    def delete(self, session_id: str) -> None:
        with self.lock:
            self._items.pop(session_id, None)
