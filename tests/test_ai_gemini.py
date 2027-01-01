"""app/ai/gemini.py with the real google-genai package and a fake server. Nothing leaves the computer."""

import ast
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

import httpx2
import pytest

from app import ai, main, settings
from app.ai import prompt
from app.ai.answer import SCHEMA
from app.ai.gemini import GeminiReader
from app.ai.reader import ReadError
from app.labels import GUIDES, SIGNS
from tests.ai_fakes import SECRET, answer, guard

KEY = "made-up-key-for-tests-only"
MODEL = settings.Settings().gemini_model


def reader(reply, seen=None):
    def server(request):
        if seen is not None:
            seen.append(request)
        if isinstance(reply, Exception):
            raise reply
        return reply if isinstance(reply, httpx2.Response) else httpx2.Response(200, json=reply)

    return GeminiReader(KEY, MODEL, 4, httpx2.Client(transport=httpx2.MockTransport(server)))


def says(text, reason="STOP"):
    return {"candidates": [{"content": {"parts": [{"text": text}], "role": "model"}, "finishReason": reason}]}


def test_the_request_that_would_go_to_google():
    seen = []
    assert reader(says(answer(danger_signs=["fire"])), seen).read(f"something is wrong {SECRET}") == answer(danger_signs=["fire"])
    (request,) = seen
    assert request.method == "POST"
    assert str(request.url) == f"https://generativelanguage.googleapis.com/v1/models/{MODEL}:generateContent"  # no key in the address
    assert request.headers["x-goog-api-key"] == KEY and request.headers["x-server-timeout"] == "10"
    assert request.extensions["timeout"]["read"] == 4
    body = json.loads(request.content)
    config = body["generationConfig"]
    assert config["responseMimeType"] == "application/json" and config["responseJsonSchema"] == SCHEMA
    rules = json.dumps(body["systemInstruction"])
    assert SECRET not in rules and KEY not in request.content.decode()
    assert SECRET in json.dumps(body["contents"]) and len(body["contents"]) == 1
    assert body["store"] is False
    assert set(body) <= {"contents", "systemInstruction", "generationConfig", "store"}  # no tools, no files, no earlier messages


@pytest.mark.parametrize(
    "reply, code",
    [
        (httpx2.Response(429, json={"error": {"code": 429, "message": SECRET, "status": "RESOURCE_EXHAUSTED"}}), "rate_limited"),
        (httpx2.Response(400, json={"error": {"code": 400, "message": SECRET, "status": "INVALID_ARGUMENT"}}), "error"),
        (httpx2.Response(403, json={"error": {"code": 403, "message": SECRET}}), "error"),
        (httpx2.Response(503, text=SECRET), "provider_down"),
        (httpx2.Response(200, text=SECRET), "error"),
        (httpx2.ReadTimeout(SECRET), "timeout"),
        (httpx2.ConnectError(SECRET), "error"),
        ({"promptFeedback": {"blockReason": "SAFETY"}}, "blocked"),
        ({"promptFeedback": {"blockReason": "PROHIBITED_CONTENT"}}, "blocked"),
        (says("", "SAFETY"), "blocked"),
        (says("{", "MAX_TOKENS"), "no_answer"),
        (says(""), "no_answer"),
        ({}, "no_answer"),
        ({"candidates": []}, "no_answer"),
    ],
    ids=str,
)
def test_every_problem_becomes_a_short_code_without_a_retry(reply, code, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    seen = []
    with pytest.raises(ReadError) as caught:
        reader(reply, seen).read(f"something is wrong {SECRET}")
    assert caught.value.code == code and caught.value.__context__ is None
    assert len(seen) == 1
    assert SECRET not in caplog.text + "".join(capfd.readouterr()) and KEY not in caplog.text


def test_only_our_own_line_is_in_the_log(caplog):
    caplog.set_level(logging.DEBUG)
    helper = guard(reader(says(answer())))
    assert helper.read(SECRET) is not None
    assert [record.name for record in caplog.records] == ["verisahay"]
    assert caplog.records[0].getMessage().startswith(f"ai=ok prompt={prompt.VERSION} model={MODEL} ms=")


def test_no_environment_variable_can_send_messages_somewhere_else(monkeypatch):
    for name, value in {
        "GOOGLE_GEMINI_BASE_URL": "https://example.com", "GOOGLE_GENAI_USE_VERTEXAI": "1", "GOOGLE_GENAI_USE_ENTERPRISE": "1",
        "GOOGLE_API_KEY": "another-made-up-key", "GOOGLE_CLOUD_PROJECT": "x", "GOOGLE_CLOUD_LOCATION": "x", "GOOGLE_GENAI_API_VERSION": "beta",
    }.items():
        monkeypatch.setenv(name, value)
    seen = []
    reader(says(answer()), seen).read("x")
    assert seen[0].url.host == "generativelanguage.googleapis.com" and seen[0].url.path.startswith("/v1/")
    assert seen[0].headers["x-goog-api-key"] == KEY


# --- settings


def test_the_ai_is_off_by_default():
    found, wrong = settings.load({})
    assert (found.use_ai, found.gemini_api_key, found.ai_time_limit, wrong) == (False, "", 4, [])
    assert ai.connect(found) is None and main.core.AI is None
    assert ai.connect(settings.load({"GEMINI_API_KEY": KEY})[0]) is None  # a key alone switches nothing on


@pytest.mark.parametrize("key", ["", " ", "short", "with space in the key", "@Microsoft.KeyVault(SecretUri=https://x.example/secrets/y)", "क" * 30])
def test_without_a_usable_key_only_the_rules_answer(key):
    found, wrong = settings.load({"USE_AI": "1", "GEMINI_API_KEY": key})
    assert wrong == ["GEMINI_API_KEY"] and found.gemini_api_key == "" and ai.connect(found) is None


def test_unclear_settings_are_the_careful_ones():
    found, wrong = settings.load({"USE_AI": "yes", "SERVE_PAGE": "yes", "GEMINI_MODEL": KEY, "AI_TIME_LIMIT": "60", "AI_PER_DAY": "0", "AI_PER_MINUTE": "x"})
    assert (found.use_ai, found.serve_page, found.gemini_model, found.ai_time_limit, found.ai_per_day, found.ai_per_minute) == (False, False, MODEL, 4, 200, 10)
    assert set(wrong) == {"USE_AI", "SERVE_PAGE", "GEMINI_MODEL", "AI_TIME_LIMIT", "AI_PER_DAY", "AI_PER_MINUTE"}


def test_with_everything_set_the_limits_are_around_the_reader():
    found, wrong = settings.load({"USE_AI": "1", "GEMINI_API_KEY": KEY, "AI_TIME_LIMIT": "2", "AI_PER_MINUTE": "3", "AI_PER_DAY": "5"})
    helper = ai.connect(found)
    assert wrong == [] and (helper._seconds, helper._per_minute, helper._per_day) == (2, 3, 5)
    assert KEY not in repr(found)


def test_a_package_that_does_not_load_does_not_stop_the_app(monkeypatch, caplog):
    monkeypatch.setitem(sys.modules, "app.ai.gemini", None)
    assert ai.connect(settings.load({"USE_AI": "1", "GEMINI_API_KEY": KEY})[0]) is None
    assert "ai=off" in caplog.text and KEY not in caplog.text


def _start(**env):
    code = "import sys, app.main as m; from fastapi.testclient import TestClient\nwith TestClient(m.app) as c: print(c.post('/v1/chat', json={'message': 'gas leak', 'allow_ai': True}).json()['urgency'])\nprint('google.genai' in sys.modules, m.core.AI is None)"
    clean = {name: value for name, value in os.environ.items() if "GEMINI" not in name and "GOOGLE" not in name}
    done = subprocess.run([sys.executable, "-B", "-c", code], cwd=Path(__file__).parent.parent, env=clean | env, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0
    return done.stdout.split(), done.stderr


def test_the_app_starts_without_a_key_and_names_only_the_setting():
    out, log = _start(USE_AI="1", GEMINI_API_KEY="bad key value")
    assert out == ["critical", "False", "True"]
    assert "setting=GEMINI_API_KEY" in log and "bad key value" not in log and "ai=off" in log


def test_the_app_starts_with_a_key_and_never_logs_it():
    out, log = _start(USE_AI="1", GEMINI_API_KEY=KEY)
    assert out == ["critical", "True", "False"] and "ai=on" in log and KEY not in log
    assert _start()[0] == ["critical", "False", "True"]


# --- the prompt files


def test_the_prompt_names_every_label():
    text = prompt.load()
    assert not [sign for sign in SIGNS if f'"{sign}"' not in text]
    assert text.count("{marker}") == 2 and "{" not in text.replace("{marker}", "")
    assert not any(f'"{guide}"' in text for guide in GUIDES if guide not in SIGNS)  # they are only in the schema, so there is one list


def test_every_prompt_is_in_the_change_log():
    log = (prompt.FOLDER / "CHANGES.md").read_text(encoding="utf-8")
    files = {file.stem for file in prompt.FOLDER.glob("read_v*.md")}
    assert prompt.VERSION in files and all(f"| `{name}` |" in log for name in files)


# --- who may import what


def _imports(file):
    tree = ast.parse(file.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (name.name for name in node.names)
        elif isinstance(node, ast.ImportFrom):
            yield from (f"{node.module}.{name.name}" for name in node.names)


def test_the_logic_does_not_know_the_ai():
    folder = Path(ai.__file__).parent.parent
    for file in folder.glob("*.py"):
        found = list(_imports(file))
        if file.name != "main.py":
            assert not [name for name in found if name.startswith(("google", "app.ai"))], file.name
        if file.name not in ("main.py", "middleware.py", "limits.py", "page.py", "mcp_server.py"):
            assert not [name for name in found if name.startswith(("fastapi", "starlette"))], file.name
    assert [file.name for file in (folder / "ai").glob("*.py") if any(name.startswith("google") for name in _imports(file))] == ["gemini.py"]
