"""Errors, trace IDs, CORS, test modes, logs and the privacy proof. All messages are made up."""

import asyncio
import json
import logging
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx2
import pytest
from fastapi.testclient import TestClient

from app import core, main
from app.main import allowed_origins, app
from app.replies import REPLIES
from tests.test_chat import clock  # noqa: F401  (a fresh session store for every test)

client = TestClient(app)
ALLOWED = "http://localhost:3000"
BLOCKED = "https://evil.example"
SECRET = "zebrasecretword"
TRACE = re.compile(r"[A-Za-z0-9_-]{1,64}")
HELLO = {"message": "there was an accident"}


def scenario(name, **kwargs):
    return client.post("/v1/chat", json=HELLO, headers={"X-Mock-Scenario": name}, **kwargs)


@pytest.fixture
def crash(monkeypatch):
    """Every chat crashes with the message text inside the exception."""

    def broken(request, **_):
        raise RuntimeError(f"crashed on {request.message}")

    monkeypatch.setattr(core, "chat", broken)


def check_error(response, status, code):
    assert response.status_code == status
    assert response.headers["content-type"] == "application/json"
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "trace_id"}
    assert body["error"]["code"] == code
    assert 0 < len(body["error"]["message"]) < 120
    assert body["error"]["trace_id"] == response.headers["X-Trace-Id"]
    assert SECRET not in response.text
    return body["error"]["message"]


# --- errors


def test_404():
    check_error(client.get(f"/v1/{SECRET}?q={SECRET}"), 404, "not_found")


def test_405_keeps_the_allow_header():
    response = client.get(f"/v1/chat?q={SECRET}")
    check_error(response, 405, "method_not_allowed")
    assert response.headers["Allow"] == "POST"


def test_422():
    response = client.post("/v1/chat", json={"message": "hi", "language": SECRET})
    assert "language" in check_error(response, 422, "invalid_request")


def test_unreadable_body_uses_our_shape():
    response = client.post(
        "/v1/chat",
        content=b'{"message": "\xff\xfe' + SECRET.encode() + b'"}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code in (400, 422)
    check_error(response, response.status_code, response.json()["error"]["code"])


def test_429():
    response = scenario("rate_limited")
    check_error(response, 429, "rate_limited")
    assert int(response.headers["Retry-After"]) > 0


def test_500_from_a_real_crash(crash):
    message = check_error(client.post("/v1/chat", json={"message": SECRET}), 500, "server_error")
    assert "If this is an emergency, call 112." in message


def test_api_docs_show_our_errors():
    responses = client.get("/openapi.json").json()["paths"]["/v1/chat"]["post"]["responses"]
    for status in ("422", "429", "500"):
        schema = responses[status]["content"]["application/json"]["schema"]
        assert schema["$ref"].endswith("/ErrorResponse")


# --- trace ID


@pytest.mark.parametrize("trace_id", ["abc-123_XYZ", "a", "a" * 64])
def test_valid_trace_id_is_kept(trace_id):
    headers = {"X-Trace-Id": trace_id}
    assert client.get("/v1/health", headers=headers).headers["X-Trace-Id"] == trace_id
    error = client.get("/nothing", headers=headers)
    assert error.headers["X-Trace-Id"] == error.json()["error"]["trace_id"] == trace_id


@pytest.mark.parametrize("trace_id", ["", "a" * 65, "has space", "a/b", "a\tb", "<script>", "é"])
def test_invalid_trace_id_is_replaced(trace_id):
    response = client.get("/v1/health", headers={"X-Trace-Id": trace_id.encode("utf-8")})
    assert response.status_code == 200
    assert response.headers["X-Trace-Id"] != trace_id
    assert TRACE.fullmatch(response.headers["X-Trace-Id"])


def test_every_response_has_its_own_trace_id(crash):
    preflight = {"Origin": ALLOWED, "Access-Control-Request-Method": "POST"}
    responses = [
        client.get("/v1/health"),
        client.get("/v1/contacts"),
        client.post("/v1/triage", json=HELLO),
        client.post("/v1/chat", json=HELLO),  # 500
        client.post("/v1/chat", json={}),
        client.delete("/v1/sessions/x"),
        client.get("/nothing"),
        client.get("/v1/chat"),
        client.options("/v1/chat", headers=preflight),
        client.options("/v1/chat", headers={**preflight, "Origin": BLOCKED}),
    ]
    ids = [response.headers["X-Trace-Id"] for response in responses]
    assert all(TRACE.fullmatch(trace_id) for trace_id in ids)
    assert len(set(ids)) == len(ids)


# --- CORS


def cors_responses(origin):
    headers = {"Origin": origin}
    return {
        200: client.get("/v1/health", headers=headers),
        404: client.get("/nothing", headers=headers),
        405: client.get("/v1/chat", headers=headers),
        422: client.post("/v1/chat", json={}, headers=headers),
        429: client.post(
            "/v1/chat", json=HELLO, headers={**headers, "X-Mock-Scenario": "rate_limited"}
        ),
        500: client.post(
            "/v1/chat", json=HELLO, headers={**headers, "X-Mock-Scenario": "server_error"}
        ),
    }


@pytest.mark.parametrize("origin", [ALLOWED, "http://localhost:5173"])
def test_allowed_origin_can_read_every_response(origin):
    for status, response in cors_responses(origin).items():
        assert response.status_code == status
        assert response.headers["Access-Control-Allow-Origin"] == origin
        exposed = response.headers["Access-Control-Expose-Headers"].lower()
        assert "x-trace-id" in exposed and "retry-after" in exposed


@pytest.mark.parametrize("origin", [BLOCKED, "null", "http://localhost:3001"])
def test_blocked_origin_gets_no_cors_headers(origin):
    for status, response in cors_responses(origin).items():
        assert response.status_code == status
        assert "Access-Control-Allow-Origin" not in response.headers


def test_preflight():
    headers = {
        "Origin": ALLOWED,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type,x-trace-id,x-mock-scenario",
    }
    response = client.options("/v1/chat", headers=headers)
    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == ALLOWED
    delete = {**headers, "Access-Control-Request-Method": "DELETE"}
    assert client.options("/v1/sessions/x", headers=delete).status_code == 200

    blocked = client.options("/v1/chat", headers={**headers, "Origin": BLOCKED})
    assert blocked.status_code == 400
    assert "Access-Control-Allow-Origin" not in blocked.headers


def test_origins_come_from_the_setting():
    default = ["http://localhost:3000", "http://localhost:5173"]
    assert allowed_origins(None) == allowed_origins("  ") == default
    assert allowed_origins(" https://a.example/ , http://localhost:8080,") == [
        "https://a.example",
        "http://localhost:8080",
    ]


@pytest.mark.parametrize("value", ["*", "a.example", "https://a.example,*", "https://a.example/x"])
def test_unsafe_or_broken_origins_are_rejected(value):
    with pytest.raises(ValueError, match="ALLOWED_ORIGINS"):
        allowed_origins(value)


# --- frontend test modes


def test_fallback_mode():
    body = scenario("fallback").json()
    assert body["fallback_used"] is True
    assert body["reply"] == REPLIES["road_accident"]["english"].text
    assert client.post("/v1/chat", json=HELLO).json()["fallback_used"] is False


def test_server_error_mode():
    check_error(scenario("server_error"), 500, "server_error")


@pytest.mark.parametrize("name", [SECRET, "", "SLOW", "fallback,slow"])
def test_unknown_mode_is_rejected(name):
    message = check_error(scenario(name), 422, "invalid_request")
    assert "x-mock-scenario" in message.lower()


def test_slow_mode_does_not_block_other_requests(monkeypatch):
    assert main.SLOW_SECONDS == 5
    monkeypatch.setattr(main, "SLOW_SECONDS", 0.6)

    async def run():
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://test") as http:
            start = time.perf_counter()

            async def timed(request):
                response = await request
                return response.status_code, time.perf_counter() - start

            slow = [
                timed(http.post("/v1/chat", json=HELLO, headers={"X-Mock-Scenario": "slow"}))
                for _ in range(50)  # more than the worker threads
            ]
            quick = timed(http.post("/v1/triage", json=HELLO))
            return await asyncio.gather(*slow, quick)

    *slow, quick = asyncio.run(run())
    assert quick[0] == 200 and quick[1] < 0.5
    assert all(status == 200 and seconds >= 0.6 for status, seconds in slow)


@pytest.mark.parametrize("name", ["fallback", "slow", "rate_limited", "server_error"])
def test_modes_do_nothing_outside_mock(monkeypatch, name):
    monkeypatch.setattr(core, "MODE", "live")
    start = time.perf_counter()
    response = scenario(name)
    assert response.status_code == 200
    assert response.json()["fallback_used"] is False
    assert time.perf_counter() - start < 1


# --- logs


def server_logs(caplog):
    """Everything logged except by httpx2: that is the test client noting its own requests.
    The real-server test below checks the complete server output, with nothing left out."""
    return "\n".join(caplog.handler.format(r) for r in caplog.records if r.name != "httpx2")


def log_lines(caplog):
    return [r.getMessage() for r in caplog.records if r.name == "verisahay"]


def test_log_line_has_only_the_agreed_parts(caplog):
    caplog.set_level(logging.DEBUG)
    headers = {"X-Trace-Id": "trace-1"}
    client.get(f"/v1/contacts?state={SECRET}", headers=headers)
    client.delete(f"/v1/sessions/{SECRET}", headers=headers)
    client.get(f"/{SECRET}", headers=headers)
    client.request(SECRET.upper(), "/v1/chat", headers=headers)
    client.post("/v1/chat", json=HELLO, headers={**headers, "X-Mock-Scenario": "server_error"})

    pattern = r"trace_id=trace-1 method=(\S+) route=(\S+) status=(\d+) ms=\d+"
    parts = [re.fullmatch(pattern, line).groups() for line in log_lines(caplog)]
    assert parts == [
        ("GET", "/v1/contacts", "200"),
        ("DELETE", "/v1/sessions/{session_id}", "204"),
        ("GET", "unmatched", "404"),
        ("OTHER", "/v1/chat", "405"),
        ("POST", "/v1/chat", "500"),
    ]
    assert SECRET not in server_logs(caplog).lower()


def test_crash_log_has_type_file_and_line_only(caplog, monkeypatch):
    caplog.set_level(logging.DEBUG)

    def broken(message, *_):
        local = {message: SECRET}
        return local[SECRET]  # a KeyError whose text is the user's word

    monkeypatch.setattr(core.rules, "detect_language", broken)
    headers = {"X-Trace-Id": "trace-2"}
    response = client.post("/v1/chat", json={"message": f"hi {SECRET}"}, headers=headers)
    check_error(response, 500, "server_error")

    crashes = [r for r in caplog.records if r.name == "verisahay.crash"]
    assert len(crashes) == 1
    assert crashes[0].exc_info is None and crashes[0].stack_info is None
    line = crashes[0].getMessage()
    found = re.fullmatch(r"trace_id=trace-2 error=KeyError at=app/core\.py:(\d+)", line)
    source = (Path(core.__file__)).read_text(encoding="utf-8").splitlines()
    assert "detect_language" in source[int(found[1]) - 1]
    assert SECRET not in server_logs(caplog)


# --- privacy proof


def test_privacy_proof_in_process(caplog, capfd, monkeypatch):
    caplog.set_level(logging.DEBUG)
    words = {"message": f"accident {SECRET}", "state": SECRET}
    chat = client.post("/v1/chat", json=words)
    session = chat.json()["session_id"]
    replies = [
        chat,
        client.post("/v1/triage", json={**words, "session_id": session}),
        client.post("/v1/chat", json={**words, "session_id": SECRET}),
        client.post("/v1/chat", json={**words, "language": SECRET, SECRET: SECRET}),
        client.post("/v1/triage", json={"message": SECRET + "a" * 2000}),
        client.get(f"/v1/contacts?type={SECRET}"),
    ]
    store = repr([core.SESSIONS.get(key) for key in core.SESSIONS._items]) + repr(
        list(core.SESSIONS._items)
    )
    assert len(core.SESSIONS) == 2

    def broken(request, **_):
        raise RuntimeError(f"crashed on {request.message}")

    monkeypatch.setattr(core, "chat", broken)
    monkeypatch.setattr(core, "triage", broken)
    replies += [client.post("/v1/chat", json=words), client.post("/v1/triage", json=words)]
    assert [r.status_code for r in replies] == [200, 200, 200, 422, 422, 422, 500, 500]

    captured = capfd.readouterr()
    assert SECRET not in "".join(r.text + str(r.headers) for r in replies)
    assert SECRET not in store
    assert SECRET not in server_logs(caplog) + captured.out + captured.err


SERVER = """
import sys, uvicorn
from app import core
from app.main import app
real = core.rules.detect_language
def detect_language(message):
    if "crashnow" in message:
        try:
            raise ValueError(message)
        except ValueError as cause:
            raise RuntimeError(f"crashed on {message}", {message: message}) from cause
    return real(message)
core.rules.detect_language = detect_language
uvicorn.run(app, port=int(sys.argv[1]), log_level="debug")
"""


def test_privacy_proof_on_a_real_server(tmp_path):
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    root = Path(__file__).parent.parent
    env = {**os.environ, "PYTHONPATH": str(root)}
    log_file = tmp_path / "server.log"
    with log_file.open("wb") as log:
        server = subprocess.Popen(
            [sys.executable, "-c", SERVER, str(port)], cwd=root, env=env, stdout=log, stderr=log
        )
        try:
            with httpx2.Client(base_url=f"http://127.0.0.1:{port}", timeout=5) as http:
                for _ in range(100):
                    try:
                        http.get("/v1/health")
                        break
                    except httpx2.TransportError:
                        time.sleep(0.1)
                replies = [
                    http.post("/v1/triage", json={"message": SECRET}),
                    http.post("/v1/chat", json={"message": SECRET}),
                    http.post("/v1/chat", json={"message": "hi", "language": SECRET}),
                    http.get(f"/v1/contacts?type={SECRET}"),
                    http.get(f"/v1/contacts?state=x&other={SECRET}"),
                    http.get(f"/{SECRET}"),
                    http.post("/v1/chat", json={"message": f"crashnow {SECRET}"}),
                    http.post("/v1/triage", json={"message": f"crashnow {SECRET}"}),
                    http.get("/v1/health"),  # still alive after the crash
                ]
        finally:
            server.kill()
            server.wait()
    text = log_file.read_text(encoding="utf-8", errors="replace")

    assert [r.status_code for r in replies] == [200, 200, 422, 422, 200, 404, 500, 500, 200]
    assert SECRET not in json.dumps([r.text for r in replies])
    assert text.count("route=/v1/chat") == 3  # the log is really being written
    assert len(re.findall(r"trace_id=\S+ error=RuntimeError at=app/core\.py:\d+\n", text)) == 2
    assert SECRET not in text and "crashnow" not in text and "Traceback" not in text
    assert " HTTP/1.1" not in text  # uvicorn's own access log is off
