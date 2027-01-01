"""Time limit, request limits and a pause after failures, around any reader.

read() always comes back in time and never raises an error of the reader. One line is logged for each call: the version
of the prompt, the model, the time and a result code. Never the message, the answer or a label.
"""

import logging
import time
from collections import deque
from collections.abc import Callable
from threading import Event, Lock, Semaphore, Thread

from app.ai.answer import parse
from app.ai.reader import Reader, ReadError
from app.labels import Labels

DAY = 24 * 3600
FAILURES_BEFORE_PAUSE = 5
PAUSE_SECONDS = 60
# Only a few requests may wait for the AI at the same time, so that threads are always left for /v1/triage.
MOST_AT_ONCE = 8
CODES = {"ok", "timeout", "error", "provider_down", "rate_limited", "blocked", "bad_answer", "unknown_label", "no_answer", "limit_minute", "limit_day", "paused", "busy"}
# These are about one message or about our own limits. They do not mean that the AI is down.
_NO_FAILURE = {"blocked", "limit_minute", "limit_day", "paused", "busy"}
logger = logging.getLogger("verisahay")


class Guard:
    def __init__(
        self,
        reader: Reader,
        seconds: float = 4,
        per_minute: int = 10,
        per_day: int = 200,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._reader = reader
        self._seconds = seconds
        self._per_minute = per_minute
        self._per_day = per_day
        self._clock = clock
        self._lock = Lock()  # only for the numbers below. It is never held while the reader works
        self._slots = Semaphore(MOST_AT_ONCE)
        self._calls: deque[float] = deque()  # the times of the last 24 hours. Lost on restart
        self._failures = 0
        self._paused_until = float("-inf")

    def read(self, message: str) -> Labels | None:
        """The labels, or None if the rules must answer alone."""
        return self.read_with_code(message)[0]

    def read_with_code(self, message: str) -> tuple[Labels | None, str]:
        start = time.perf_counter()
        code = self._refuse()
        labels = None
        if code is None:
            labels, code = self._call(message)
            self._remember(code)
        logger.info("ai=%s %s ms=%d", code, self._reader.name, (time.perf_counter() - start) * 1000)
        return labels, code

    def _refuse(self) -> str | None:
        """Why no call may be made now, or None. Then the call is counted and has a slot."""
        now = self._clock()
        with self._lock:
            while self._calls and self._calls[0] <= now - DAY:
                self._calls.popleft()
            if now < self._paused_until:
                return "paused"
            if len(self._calls) >= self._per_day:
                return "limit_day"
            if len(self._calls) >= self._per_minute and self._calls[-self._per_minute] > now - 60:
                return "limit_minute"
            if not self._slots.acquire(blocking=False):
                return "busy"
            self._calls.append(now)
            return None

    def _remember(self, code: str) -> None:
        with self._lock:
            if code == "ok":
                self._failures = 0
            elif code not in _NO_FAILURE:
                self._failures += 1
                if self._failures >= FAILURES_BEFORE_PAUSE:
                    # After the pause one more failure is enough for the next pause.
                    self._paused_until = self._clock() + PAUSE_SECONDS

    def _call(self, message: str) -> tuple[Labels | None, str]:
        """Read in another thread. If it takes too long it is left alone, and its answer is never used."""
        found: list[tuple[Labels | None, str]] = []
        done = Event()

        def work() -> None:
            try:
                found.append((parse(self._reader.read(message)), "ok"))
            except ReadError as error:
                found.append((None, error.code if error.code in CODES else "error"))
            except BaseException:  # its text may contain the message, so it is dropped
                found.append((None, "error"))
            finally:
                self._slots.release()
                done.set()

        try:
            Thread(target=work, daemon=True, name="ai").start()  # daemon: a call that hangs cannot stop a shutdown
        except RuntimeError:
            self._slots.release()
            return None, "error"
        if not done.wait(self._seconds):
            return None, "timeout"
        return found[0]
