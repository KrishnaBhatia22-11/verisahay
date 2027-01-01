"""app/ai/guard.py: the time limit, the request limits, the pause and the log line."""

import logging
import re
import threading
import time

import pytest

from app.ai import guard as guard_file
from app.ai.guard import DAY, MOST_AT_ONCE, PAUSE_SECONDS, Guard
from app.ai.reader import FakeReader, ReadError
from app.labels import Labels
from tests.ai_fakes import READERS, SECRET, Hanging, answer, guard


class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


def failing(code="error"):
    def read(_message):
        raise ReadError(code)

    return FakeReader(read)


def test_the_normal_limits():
    limits = Guard(FakeReader(""))
    assert (limits._seconds, limits._per_minute, limits._per_day) == (4, 10, 200)
    assert (guard_file.FAILURES_BEFORE_PAUSE, PAUSE_SECONDS) == (5, 60)


@pytest.mark.parametrize("name", READERS)
def test_no_reader_can_break_it_or_put_text_into_the_log(name, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    reader = READERS[name]()
    labels, code = guard(reader, seconds=0.3).read_with_code(f"{SECRET} {{\"a\": 1}}")
    assert code in guard_file.CODES and (labels is not None) == (code == "ok")
    assert labels is None or isinstance(labels, Labels)
    line = r"ai=[a-z_]+ prompt=none model=fake ms=\d+"
    assert [bool(re.fullmatch(line, record.getMessage())) for record in caplog.records] == [True]
    assert SECRET not in caplog.text + "".join(capfd.readouterr())
    if isinstance(reader, Hanging):
        reader.go.set()


def test_a_reader_that_hangs_is_left_alone_after_the_time_limit():
    reader = Hanging()
    start = time.perf_counter()
    assert guard(reader, seconds=0.2).read_with_code("x") == (None, "timeout")
    assert 0.15 < time.perf_counter() - start < 2
    reader.go.set()


def test_no_retry():
    reader = failing()
    guard(reader).read("x")
    assert len(reader.seen) == 1


@pytest.mark.parametrize("code", ["error", "timeout", "rate_limited", "bad_answer", "unknown_label", "no_answer"])
def test_a_pause_after_five_failures_in_a_row(clock, code):
    reader = failing(code)
    limits = guard(reader, clock=clock)
    assert [limits.read_with_code("x")[1] for _ in range(7)] == [code] * 5 + ["paused"] * 2
    assert len(reader.seen) == 5
    clock.now += PAUSE_SECONDS - 1
    assert limits.read_with_code("x")[1] == "paused"
    clock.now += 1
    # One try. If it fails too, the next pause starts at once.
    assert [limits.read_with_code("x")[1] for _ in range(2)] == [code, "paused"]


def test_a_good_answer_starts_the_count_again(clock):
    good = [False] * 4 + [True] + [False] * 5
    reader = FakeReader(lambda _m: answer() if good.pop(0) else "{")
    limits = guard(reader, clock=clock)
    assert [limits.read_with_code("x")[1] for _ in range(11)] == ["bad_answer"] * 4 + ["ok"] + ["bad_answer"] * 5 + ["paused"]


def test_one_user_cannot_switch_the_ai_off_with_blocked_messages(clock):
    limits = guard(failing("blocked"), clock=clock)
    assert {limits.read_with_code("x")[1] for _ in range(20)} == {"blocked"}


def test_the_limit_for_a_minute(clock):
    limits = guard(answer(), per_minute=3, clock=clock)
    assert [limits.read_with_code("x")[1] for _ in range(5)] == ["ok"] * 3 + ["limit_minute"] * 2
    clock.now += 59.9
    assert limits.read_with_code("x")[1] == "limit_minute"
    clock.now += 0.1
    assert limits.read_with_code("x")[1] == "ok"


def test_the_limit_for_any_24_hours(clock):
    limits = guard(answer(), per_day=4, clock=clock)
    codes = []
    for _ in range(6):
        codes.append(limits.read_with_code("x")[1])
        clock.now += 3600
    assert codes == ["ok"] * 4 + ["limit_day"] * 2
    clock.now += DAY - 6 * 3600
    assert limits.read_with_code("x")[1] == "ok"
    assert limits.read_with_code("x")[1] == "limit_day"


def test_failed_calls_count_too(clock):
    limits = guard(failing("blocked"), per_day=2, clock=clock)
    assert [limits.read_with_code("x")[1] for _ in range(3)] == ["blocked", "blocked", "limit_day"]


def test_only_a_few_calls_at_the_same_time(clock):
    reader = Hanging()
    limits = guard(reader, seconds=0.5, clock=clock)
    codes = []
    threads = [threading.Thread(target=lambda: codes.append(limits.read_with_code("x")[1])) for _ in range(MOST_AT_ONCE + 4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(codes) == ["busy"] * 4 + ["timeout"] * MOST_AT_ONCE
    reader.go.set()
    clock.now += PAUSE_SECONDS  # so many timeouts started a pause
    for _ in range(100):  # the places are free again when the calls end
        if limits.read_with_code("x")[1] == "ok":
            break
        time.sleep(0.02)
    else:
        pytest.fail("a place was never free again")


def test_no_thread_left(monkeypatch):
    def no_thread(*_args, **_more):
        raise RuntimeError("can't start new thread")

    limits = guard(answer())
    with monkeypatch.context() as broken:
        broken.setattr(guard_file.Thread, "start", no_thread)
        assert {limits.read_with_code("x")[1] for _ in range(4)} == {"error"}
    assert limits.read_with_code("x")[1] == "ok"
