"""The incident record in a SQLite file. Labels only, never message text. Must not import FastAPI.

SafeStore has the same methods as SessionStore in app/sessions.py, so core.py does not know which one it uses.
For another database, such as PostgreSQL, write a class with the methods of SqliteFile.

Help must never depend on the database. SafeStore keeps a copy of the labels in memory, and works with that copy
while the database is locked, damaged or gone.
"""

import hashlib
import json
import logging
import sqlite3
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, fields, replace
from pathlib import Path
from threading import RLock
from typing import Any, get_args

from app.guide_rules import HINTS
from app.people import Who
from app.questions import Question
from app.schemas import IncidentType, Language
from app.sessions import LIFETIME, MAX_SESSIONS, AiNotes, Session, SessionStore, Support

FILE_ERRORS = (sqlite3.Error, OSError, ValueError)  # ValueError: a path that cannot exist
RETRY_SECONDS = 30  # after an error, use only memory for this long
FILE_VERSION = 1
logger = logging.getLogger("verisahay")


def key_of(session_id: str) -> str:
    """Only this hash is stored. Session IDs are long and random, so it cannot be turned back."""
    return hashlib.sha256(session_id.encode("utf-8", "surrogatepass")).hexdigest()


def _to_text(session: Session) -> str:
    return json.dumps(asdict(session), default=sorted)  # only a frozenset is unknown to json


_ALLOWED = {
    "incident_type": get_args(IncidentType),
    "who": get_args(Who),
    "support": get_args(Support),
    "pending": (None, *get_args(Question)),
    "language": (None, *get_args(Language)),
}
_YES_OR_NO = ("discreet", "small_cut", "stuck", "damage")


def _notes(values: Any) -> AiNotes | None:
    """The findings of an AI, with the same checks as the labels of the rules."""
    if set(values) != {field.name for field in fields(AiNotes)} or not all(isinstance(values[name], bool) for name in ("child", "sent", "discreet")):
        return None
    if any(values[name] not in _ALLOWED[name] for name in ("incident_type", "who", "pending")):
        return None
    lists = {name: values[name] for name in ("signs", "hints", "asked", "answered")}
    if not all(isinstance(found, list) and all(isinstance(item, str) for item in found) for found in lists.values()):
        return None
    if not set(lists["hints"]) <= set(HINTS) or not {*lists["asked"], *lists["answered"]} <= set(get_args(Question)):
        return None
    return AiNotes(**{**values, **{name: frozenset(found) for name, found in lists.items()}, "signs": tuple(lists["signs"])})


def _from_text(text: str) -> Session | None:
    """None if the row cannot be read. The user then gets help in a new session."""
    try:
        values = json.loads(text)
        # A row from before version 1.1 has no "ai". Its dangers must not be lost after an update.
        notes = _notes(values.pop("ai")) if "ai" in values else AiNotes()
        if notes is None:
            return None
        values["ai"] = notes
        values.setdefault("language", None)  # also newer than some rows
        newest = values.setdefault("now", None)
        if newest is not None:
            values["now"] = _from_text(json.dumps(newest))
            if values["now"] is None or values["now"].now:
                return None
        if set(values) != {field.name for field in fields(Session)}:
            return None
        if any(values[name] not in allowed for name, allowed in _ALLOWED.items()):
            return None
        if not all(isinstance(values[name], bool) for name in _YES_OR_NO):
            return None
        signs = values["danger_signs"]
        if not isinstance(signs, list) or not all(isinstance(sign, str) for sign in signs):
            return None
        for name in ("asked", "answered"):
            values[name] = frozenset(values[name])
            if not values[name] <= set(get_args(Question)):
                return None
        if not isinstance(values["hints"], list) or not set(values["hints"]) <= set(HINTS):
            return None
        values["hints"] = frozenset(values["hints"])
        return Session(**{**values, "danger_signs": tuple(signs)})
    except (ValueError, TypeError, AttributeError, RecursionError):
        return None


class SqliteFile:
    """The rows in the file. Every method may raise sqlite3.Error. SafeStore holds a lock around each call."""

    def __init__(self, path: Path | str, busy_seconds: float = 0.25) -> None:
        self._path = path
        self._busy_seconds = busy_seconds
        self._connection: sqlite3.Connection | None = None

    def _open(self) -> sqlite3.Connection:
        if self._connection:
            return self._connection
        connection = sqlite3.connect(
            self._path, timeout=self._busy_seconds, isolation_level=None, check_same_thread=False
        )
        try:
            # Overwrite deleted rows with zeros, so that no old label stays in the file.
            connection.execute("PRAGMA secure_delete = ON")
            connection.execute("PRAGMA synchronous = NORMAL")
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, FILE_VERSION):
                raise sqlite3.DatabaseError("unknown schema version")
            if version == 0:
                connection.execute("BEGIN IMMEDIATE")
                connection.execute(
                    "CREATE TABLE IF NOT EXISTS sessions (key TEXT PRIMARY KEY, updated REAL NOT NULL, labels TEXT NOT NULL)"
                )
                connection.execute("CREATE INDEX IF NOT EXISTS by_time ON sessions (updated)")
                connection.execute(f"PRAGMA user_version = {FILE_VERSION}")
                connection.execute("COMMIT")
        except sqlite3.Error:
            connection.close()
            raise
        self._connection = connection
        return connection

    def begin(self, now: float) -> None:
        """Lock the file, also for other processes, and delete expired rows."""
        connection = self._open()
        connection.execute("BEGIN IMMEDIATE")
        # After the clock was set back, a row must not live longer than its 60 minutes.
        connection.execute("UPDATE sessions SET updated = ? WHERE updated > ?", (now, now))
        connection.execute("DELETE FROM sessions WHERE updated <= ?", (now - LIFETIME,))

    def commit(self) -> None:
        self._open().execute("COMMIT")

    def get(self, key: str) -> tuple[float, str] | None:
        return self._open().execute("SELECT updated, labels FROM sessions WHERE key = ?", (key,)).fetchone()

    def save(self, key: str, now: float, labels: str, max_rows: int) -> None:
        connection = self._open()
        connection.execute("INSERT OR REPLACE INTO sessions VALUES (?, ?, ?)", (key, now, labels))
        connection.execute(
            "DELETE FROM sessions WHERE key IN (SELECT key FROM sessions ORDER BY updated DESC LIMIT -1 OFFSET ?)",
            (max_rows,),
        )

    def delete(self, key: str) -> None:
        self._open().execute("DELETE FROM sessions WHERE key = ?", (key,))

    def count(self) -> int:
        return self._open().execute("SELECT count(*) FROM sessions").fetchone()[0]

    def close(self) -> None:
        """Also undoes a change that was not finished."""
        if self._connection:
            self._connection.close()
            self._connection = None


class SafeStore:
    """SessionStore with a file behind it. No method raises an error of the database."""

    def __init__(
        self,
        file: SqliteFile,
        clock: Callable[[], float] = time.time,
        retry_clock: Callable[[], float] = time.monotonic,
        max_sessions: int = MAX_SESSIONS,
    ) -> None:
        self._file = file
        self._clock = clock
        self._retry_clock = retry_clock
        self._max_sessions = max_sessions
        self._memory = SessionStore(clock=clock, max_sessions=max_sessions)
        self._lock = RLock()
        self._depth = 0  # transactions can be inside each other
        self._file_works = False  # the file takes part in the current transaction
        self._retry_at = float("-inf")
        # Changes that are not in the file yet: the key, and the time of the change.
        self._unsaved: dict[str, float] = {}
        self._undeleted: dict[str, float] = {}

    def _use_file(self, action: Callable[..., Any], *values: object) -> Any:
        """Call the file. After an error, only memory is used until the next try."""
        try:
            return action(*values)
        except FILE_ERRORS as error:
            self._file_works = False
            self._retry_at = self._retry_clock() + RETRY_SECONDS
            logger.warning("store=memory error=%s", type(error).__name__)
            self._file.close()
            return None

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """Hold this while reading, changing and saving a session."""
        with self._lock:
            self._depth += 1
            try:
                if self._depth == 1:
                    self._start()
                yield
            finally:
                self._depth -= 1
                if self._depth == 0:
                    self._finish()

    def _start(self) -> None:
        self._file_works = self._retry_clock() >= self._retry_at
        if self._file_works:
            self._use_file(self._file.begin, self._clock())
        # Catch up on what was missed while the file did not work.
        for key in list(self._undeleted):
            if self._file_works:
                self._use_file(self._file.delete, key)
        for key in list(self._unsaved):
            if self._file_works and (copy := self._memory.get_with_time(key)):
                session = _joined(self._stored(key), copy[1])
                self._memory.replace(key, session)
                self._write(key, session, copy[0])

    def _finish(self) -> None:
        if self._file_works:
            self._use_file(self._file.commit)
        if self._file_works:
            self._unsaved.clear()
            self._undeleted.clear()
        else:
            # The file deletes rows of this age by itself as soon as it works again.
            oldest = self._clock() - LIFETIME
            for waiting in (self._unsaved, self._undeleted):
                for key in [key for key, changed in waiting.items() if changed <= oldest]:
                    del waiting[key]
        self._file_works = False

    def _stored(self, key: str) -> Session | None:
        row = self._use_file(self._file.get, key) if self._file_works else None
        return _from_text(row[1]) if row else None

    def _write(self, key: str, session: Session, changed: float) -> None:
        self._use_file(self._file.save, key, changed, _to_text(session), self._max_sessions)

    def __len__(self) -> int:
        with self.transaction():
            count = self._use_file(self._file.count) if self._file_works else None
            return len(self._memory) if count is None else count

    def get(self, session_id: str | None) -> Session | None:
        if not session_id:
            return None
        key = key_of(session_id)
        with self.transaction():
            stored = self._stored(key)
            # While the file works it decides, because another process may have deleted the session.
            if not self._file_works:
                return self._memory.get(key)
            if stored is None:
                self._memory.delete(key)  # another process deleted it, or it is too old
            return stored

    def save(self, session_id: str, session: Session) -> None:
        key = key_of(session_id)
        with self.transaction():
            self._memory.save(key, session)
            self._unsaved[key] = self._clock()
            self._undeleted.pop(key, None)
            if self._file_works:
                self._write(key, session, self._clock())

    def delete(self, session_id: str) -> None:
        key = key_of(session_id)
        with self.transaction():
            self._memory.delete(key)
            self._unsaved.pop(key, None)
            self._undeleted[key] = self._clock()
            if self._file_works:
                self._use_file(self._file.delete, key)

    def purge(self) -> None:
        """Delete expired sessions now. The app calls this every minute."""
        with self.transaction():
            self._memory.purge()

    def close(self) -> None:
        with self._lock:
            self._file.close()


def _joined(stored: Session | None, newer: Session) -> Session:
    """After a break, no danger sign of either side may be lost."""
    if stored is None:
        return newer
    signs = dict.fromkeys([*stored.danger_signs, *newer.danger_signs])
    hints = newer.hints | stored.hints
    if {"choking", "choking_baby"} & newer.hints:
        hints -= {"choking_child"}  # the age is known now
    notes = replace(
        newer.ai,
        signs=tuple(dict.fromkeys([*stored.ai.signs, *newer.ai.signs])),
        hints=newer.ai.hints | stored.ai.hints,
        child=newer.ai.child or stored.ai.child,
        sent=newer.ai.sent or stored.ai.sent,
        discreet=newer.ai.discreet or stored.ai.discreet,
    )
    discreet = newer.discreet or stored.discreet
    language = newer.language or stored.language
    return replace(newer, danger_signs=tuple(signs), discreet=discreet, hints=hints, language=language, ai=notes)


def open_store(path: str, max_sessions: int) -> SessionStore | SafeStore:
    """path is the setting SESSION_DB. Empty means memory only."""
    if not path:
        return SessionStore(max_sessions=max_sessions)
    return SafeStore(SqliteFile(path), max_sessions=max_sessions)
