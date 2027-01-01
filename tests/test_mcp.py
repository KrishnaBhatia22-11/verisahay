"""The MCP connector: the real client of the mcp package talks to the real app over HTTP. The key is made up."""

import asyncio
import logging
import os
import subprocess
import sys
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path
from socket import socket

import httpx2
import pytest
import uvicorn
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from app import core, main, mcp_server, settings
from app.contacts import ALL_CONTACTS, BY_INCIDENT
from app.replies import NOTICE, REPLIES

KEY = "made-up-key-for-tests-0123456789"
SECRET = "PRIVATE-WORDS"
ACCEPT = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
LIST = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}


@pytest.fixture(scope="module")
def address():
    """The whole app with the connector, on a free port."""
    routes = list(main.app.router.routes)
    main.CONNECTOR = mcp_server.add_connector(main.app, KEY)
    place = socket()
    place.bind(("127.0.0.1", 0))
    server = uvicorn.Server(uvicorn.Config(main.app, log_level="critical", access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [place]}, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.02)
    yield f"http://127.0.0.1:{place.getsockname()[1]}"
    server.should_exit = True
    thread.join(5)
    main.CONNECTOR = None
    main.app.router.routes[:] = routes


@pytest.fixture(autouse=True)
def fresh_limits():
    main.LIMITER.reset()
    yield
    main.LIMITER.reset()


@asynccontextmanager
async def connect(address, key=KEY):
    headers = {"X-API-Key": key} if key is not None else {}
    async with httpx2.AsyncClient(headers=headers, timeout=20, trust_env=False) as http:
        async with Client(streamable_http_client(f"{address}/mcp", http_client=http)) as client:
            yield client


def call(address, name, arguments, key=KEY):
    async def go():
        async with connect(address, key) as client:
            return await client.call_tool(name, arguments)

    return asyncio.run(go())


def post(address, body=LIST, **headers):
    return httpx2.post(f"{address}/mcp", json=body, headers={**ACCEPT, **headers}, trust_env=False)


def test_three_tools_that_say_when_to_use_them(address):
    async def go():
        async with connect(address) as client:
            return (await client.list_tools()).tools

    tools = {tool.name: tool for tool in asyncio.run(go())}
    assert set(tools) == {"incident_get_guidance", "incident_triage", "incident_find_contacts"}
    for tool in tools.values():
        assert all(text in tool.description for text in ("Use this", "Do not use it", "has not called", "112"))
        assert not tool.annotations.destructive_hint and tool.annotations.open_world_hint is False
    assert tools["incident_get_guidance"].input_schema["required"] == ["message"]
    # Nobody can switch on the AI through this way, and it is not offered.
    assert not any("ai" in str(name).split("_") for tool in tools.values() for name in tool.input_schema["properties"])


@pytest.mark.parametrize(
    "message", ["bike accident hua hai, dost ka khoon beh raha hai", "मेरे पिता के सीने में दर्द है", "I shared my OTP and lost money 😢"]
)
def test_guidance_and_triage_are_the_same_as_in_the_api(address, message):
    for name, path in (("incident_get_guidance", "chat"), ("incident_triage", "triage")):
        result = call(address, name, {"message": message})
        api = httpx2.post(f"{address}/v1/{path}", json={"message": message}, trust_env=False).json()
        found = result.structured_content
        assert not result.is_error and {**found, "session_id": ""} == {**api, "session_id": ""}
        assert found["notice"] in NOTICE.values()


def test_a_talk_goes_on_with_the_session_id(address):
    first = call(address, "incident_get_guidance", {"message": "bike accident, he is bleeding a lot"}).structured_content
    second = call(address, "incident_get_guidance", {"message": "no", "session_id": first["session_id"]}).structured_content
    assert second["session_id"] == first["session_id"]
    assert REPLIES["medical_emergency"]["english"].steps[1] in [step["text"] for step in second["steps"]]


def test_the_language_can_be_chosen(address):
    found = call(address, "incident_get_guidance", {"message": "I am bleeding", "language": "hindi"}).structured_content
    assert found["language"] == "hindi"


def test_contacts(address):
    def numbers(arguments):
        return [contact["number"] for contact in call(address, "incident_find_contacts", arguments).structured_content["contacts"]]

    assert numbers({}) == [contact.number for contact in ALL_CONTACTS]
    assert numbers({"incident_type": "cyber_fraud"}) == [contact.number for contact in BY_INCIDENT["cyber_fraud"]]


@pytest.mark.parametrize("key", [None, "", "wrong", KEY + "x", KEY[:-1], "ключ".encode()])
def test_a_missing_or_wrong_key_is_refused(address, key):
    headers = {} if key is None else {"X-API-Key": key}
    response = post(address, **headers)
    assert response.status_code == 401 and response.json()["error"]["code"] == "no_access"
    assert "112" in response.text and KEY not in response.text
    if key is None or isinstance(key, str):
        with pytest.raises(BaseException):  # the client gives up, whatever kind of error it uses
            call(address, "incident_find_contacts", {}, key)


@pytest.mark.parametrize("method", ["GET", "DELETE", "PUT"])
def test_only_post_is_allowed(address, method):
    assert httpx2.request(method, f"{address}/mcp", headers={"X-API-Key": KEY}, trust_env=False).status_code == 405
    assert httpx2.request(method, f"{address}/mcp", trust_env=False).status_code == 401


def test_a_web_page_cannot_use_it_but_any_host_name_works(address):
    assert post(address, **{"X-API-Key": KEY, "Origin": "https://evil.example"}).status_code == 403
    assert post(address, **{"X-API-Key": KEY, "Host": "verisahay.example"}).status_code not in (401, 403, 421)


@pytest.mark.parametrize(
    "name, arguments",
    [
        ("incident_get_guidance", {"message": [SECRET]}),
        ("incident_get_guidance", {"message": f"{SECRET} " * 300}),
        ("incident_get_guidance", {"message": "   "}),
        ("incident_get_guidance", {}),
        ("incident_get_guidance", {"message": "hi", "language": SECRET}),
        ("incident_triage", {"message": {"a": SECRET}}),
        ("incident_find_contacts", {"incident_type": SECRET}),
        (SECRET, {}),
    ],
)
def test_an_error_names_112_and_never_repeats_the_input(address, name, arguments, caplog, capfd):
    caplog.set_level(logging.INFO)
    result = call(address, name, arguments)
    out, err = capfd.readouterr()
    assert result.is_error and "112" in result.content[0].text
    assert SECRET not in result.content[0].text + out + err + "".join(record.getMessage() for record in caplog.records if record.name.startswith("verisahay"))


def test_a_crash_says_nothing_about_the_message(address, monkeypatch, capfd):
    def broken(*_args, **_more):
        raise RuntimeError(SECRET)

    monkeypatch.setattr(core, "chat", broken)
    result = call(address, "incident_get_guidance", {"message": SECRET})
    out, err = capfd.readouterr()
    assert result.is_error and "112" in result.content[0].text and SECRET not in result.content[0].text + out + err


@pytest.mark.parametrize("content", [b'{"' + SECRET.encode(), b"", b"[" * 15_000, b"\xff\xfe" + SECRET.encode(), b'{"a":' * 5_000])
def test_a_broken_request_is_refused_without_repeating_it(address, content, capfd):
    response = httpx2.post(f"{address}/mcp", content=content, headers={**ACCEPT, "X-API-Key": KEY}, trust_env=False)
    out, err = capfd.readouterr()
    assert 400 <= response.status_code < 600 and SECRET not in response.text + out + err
    assert post(address, **{"X-API-Key": KEY}).status_code < 500  # it still works


def test_it_has_the_same_limits_as_the_api(address, monkeypatch):
    big = {**LIST, "params": {"x": "a" * core.SETTINGS.max_body_bytes}}
    assert post(address, big, **{"X-API-Key": KEY}).status_code == 413
    main.LIMITER.reset()
    monkeypatch.setattr(core, "SETTINGS", core.replace(core.SETTINGS, requests_per_minute=3))
    codes = [post(address, **{"X-API-Key": KEY}).status_code for _ in range(4)]
    assert codes[3] == 429 and 429 not in codes[:3]
    assert httpx2.post(f"{address}/v1/chat", json={"message": "hi"}, trust_env=False).status_code == 429  # one limit for both


def test_it_never_asks_the_ai(address, monkeypatch):
    class Never:
        def read(self, _message):
            raise AssertionError("asked")

    monkeypatch.setattr(core, "AI", Never())
    assert call(address, "incident_get_guidance", {"message": "something strange happened"}).structured_content["ai_used"] is False


def test_it_does_not_exist_without_a_key():
    for value in ("", "short", "has spaces in it, so it is no key"):
        found, wrong = settings.load({"MCP_KEY": value})
        assert found.mcp_key == "" and wrong == (["MCP_KEY"] if value else [])
    found, _ = settings.load({"MCP_KEY": KEY})
    assert found.mcp_key == KEY and KEY not in repr(found)
    code = "import sys, app.main; assert not any(getattr(r, 'path', '') == '/mcp' for r in app.main.app.routes); assert 'mcp' not in sys.modules"
    env = {name: value for name, value in os.environ.items() if name != "MCP_KEY"}
    subprocess.run([sys.executable, "-c", code], check=True, cwd=Path(__file__).parent.parent, env=env)
    code = "import app.main; assert app.main.CONNECTOR and any(getattr(r, 'path', '') == '/mcp' for r in app.main.app.routes)"
    subprocess.run([sys.executable, "-c", code], check=True, cwd=Path(__file__).parent.parent, env={**env, "MCP_KEY": KEY})
