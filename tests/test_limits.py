"""Limits for body size, "state", requests per minute and sessions. All limits are settings."""

import json
import logging
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app import core, settings
from app.limits import RateLimiter
from app.main import app
from tests.test_chat import client, clock  # noqa: F401

ORIGIN = {"Origin": "http://localhost:3000"}


@pytest.fixture
def limits(monkeypatch):
    def use(**values):
        monkeypatch.setattr(core, "SETTINGS", replace(core.SETTINGS, **values))

    return use


def send(message="hello", caller=client, **headers):
    return caller.post("/v1/chat", json={"message": message}, headers=headers)


def check_error(response, status, code):
    assert response.status_code == status, response.text
    error = response.json()["error"]
    assert set(error) == {"code", "message", "trace_id"}
    assert error["code"] == code
    assert "112" in error["message"]
    assert response.headers["X-Trace-Id"] == error["trace_id"]


# --- requests per minute


def test_too_many_requests(limits):
    limits(requests_per_minute=3)
    assert [send().status_code for _ in range(3)] == [200, 200, 200]
    response = send(**ORIGIN)
    check_error(response, 429, "rate_limited")
    assert 1 <= int(response.headers["Retry-After"]) <= 20
    # The browser may read the error and the header.
    assert response.headers["Access-Control-Allow-Origin"] == ORIGIN["Origin"]
    assert "Retry-After" in response.headers["Access-Control-Expose-Headers"]


def test_a_limited_user_can_still_get_the_helplines_and_delete(limits):
    limits(requests_per_minute=1)
    session = send().json()["session_id"]
    assert send().status_code == 429
    for _ in range(20):
        assert client.get("/v1/contacts").json()["contacts"][0]["number"] == "112"
        assert client.get("/v1/health").status_code == 200
    assert client.delete(f"/v1/sessions/{session}").status_code == 204
    assert core.SESSIONS.get(session) is None


def test_delete_has_its_own_limit(limits):
    limits(requests_per_minute=2)
    codes = [client.delete("/v1/sessions/x").status_code for _ in range(3)]
    assert codes == [204, 204, 429]
    assert send().status_code == 200


def test_clients_are_limited_apart(limits):
    limits(requests_per_minute=1)
    one, two = (TestClient(app, client=(address, 1)) for address in ("192.0.2.1", "192.0.2.2"))
    assert [send(caller=c).status_code for c in (one, one, two, two)] == [200, 429, 200, 429]


def test_a_forged_address_does_not_help(limits):
    limits(requests_per_minute=1)
    send()
    assert send(**{"X-Forwarded-For": "192.0.2.77", "X-Real-IP": "192.0.2.78"}).status_code == 429


def test_preflight_requests_are_free(limits):
    limits(requests_per_minute=1)
    for _ in range(5):
        headers = {**ORIGIN, "Access-Control-Request-Method": "POST"}
        assert client.options("/v1/chat", headers=headers).status_code == 200
    assert send().status_code == 200


class Time:
    now = 100.0

    def __call__(self):
        return self.now


def test_requests_come_back_with_time():
    time = Time()
    limiter = RateLimiter(clock=time)
    assert [limiter.wait_seconds("a", 60) for _ in range(61)] == [0] * 60 + [1]
    time.now += 1
    assert (limiter.wait_seconds("a", 60), limiter.wait_seconds("a", 60)) == (0, 1)
    time.now += 3600
    assert [limiter.wait_seconds("a", 60) for _ in range(61)] == [0] * 60 + [1]
    time.now -= 5000  # the clock was set back
    assert limiter.wait_seconds("a", 60) in (0, 1)


def test_one_ipv6_network_is_one_client():
    limiter = RateLimiter(clock=Time())
    assert limiter.wait_seconds(limiter.client_of("2001:db8:1:2::1"), 1) == 0
    assert limiter.wait_seconds(limiter.client_of("2001:db8:1:2:ffff::9"), 1) > 0
    assert limiter.wait_seconds(limiter.client_of("2001:db8:1:3::1"), 1) == 0
    assert limiter.client_of("not an address") == limiter.client_of("not an address")


def test_the_limiter_does_not_grow_without_end():
    limiter = RateLimiter(clock=Time(), max_clients=100)
    for number in range(1000):
        limiter.wait_seconds(str(number), 5)
    assert len(limiter) == 100


def test_the_address_is_not_logged(limits, caplog):
    limits(requests_per_minute=1)
    caller = TestClient(app, client=("192.0.2.55", 1))
    with caplog.at_level(logging.INFO, logger="verisahay"):
        send(caller=caller), send(caller=caller)
    assert "status=429" in caplog.text and "192.0.2" not in caplog.text


# --- body size


def test_a_large_body_is_refused(limits):
    response = client.post("/v1/chat", content=b'{"message": "' + b"zebra" * 20_000 + b'"}', headers=ORIGIN)
    check_error(response, 413, "too_large")
    assert "zebra" not in response.text
    assert response.headers["Access-Control-Allow-Origin"] == ORIGIN["Origin"]


def test_a_large_body_without_a_length_is_refused():
    def pieces():
        yield b'{"message": "'
        for _ in range(1000):
            yield b"zebra" * 100

    check_error(client.post("/v1/triage", content=pieces()), 413, "too_large")


def test_a_body_in_many_pieces_arrives_whole():
    def pieces():
        for letter in '{"message": "my father has chest pain"}':
            yield letter.encode()
            yield b""

    response = client.post("/v1/chat", content=pieces(), headers={"Content-Type": "application/json"})
    assert response.json()["urgency"] == "critical"


@pytest.mark.parametrize("length", ["-1", "abc", "5", "99999999999999999999"])
def test_a_wrong_length_header_never_crashes(length):
    response = client.post("/v1/chat", content=b'{"message": "hello"}', headers={"Content-Length": length})
    assert response.status_code in (200, 400, 413, 422)


def test_the_longest_allowed_message_always_fits():
    # An emoji needs 12 bytes when it is written as \\ud83d\\ude00.
    body = json.dumps({"message": "😀" * 2000}).encode()
    assert len(body) > 24_000
    assert client.post("/v1/chat", content=body, headers={"Content-Type": "application/json"}).status_code == 200


def test_the_body_limit_is_a_setting(limits):
    limits(max_body_bytes=30)
    check_error(send("a longer message than allowed"), 413, "too_large")


# --- state


def test_state_is_limited():
    long = "x" * 101
    for response in (
        client.post("/v1/chat", json={"message": "hi", "state": long}),
        client.get("/v1/contacts", params={"state": long}),
    ):
        assert response.status_code == 422
        assert response.json()["error"]["message"] == "Missing or invalid: state"
        assert long not in response.text
    assert client.get("/v1/contacts", params={"state": "Haryana"}).json()["state_supported"]


# --- settings


def test_defaults():
    found, wrong = settings.load({})
    assert (found.max_body_bytes, found.max_state_length, found.requests_per_minute, found.max_sessions) == (
        32_768, 100, 120, 10_000,
    )
    assert wrong == []
    # One client cannot push out the sessions of the others: they expire first.
    assert found.max_sessions > found.requests_per_minute * 60


@pytest.mark.parametrize("name", ["MAX_BODY_BYTES", "MAX_STATE_LENGTH", "REQUESTS_PER_MINUTE", "MAX_SESSIONS"])
@pytest.mark.parametrize("value", ["abc", "-5", "0", "1.5", "99999999999999999", "१२०", "1e3", "zebra-key"])
def test_a_wrong_number_uses_the_default_and_is_reported(name, value):
    assert settings.load({name: value}) == (settings.Settings(), [name])


def test_good_numbers_are_used():
    env = {"MAX_BODY_BYTES": "40000", "MAX_STATE_LENGTH": "50", "REQUESTS_PER_MINUTE": " 30 ", "MAX_SESSIONS": "500"}
    found, wrong = settings.load(env)
    assert (found.max_body_bytes, found.max_state_length, found.requests_per_minute, found.max_sessions) == (
        40000, 50, 30, 500,
    )
    assert wrong == []
