"""Run the examples of docs/API_GUIDE.md against the app, so that the guide cannot become wrong."""

import json
import re
from dataclasses import fields
from datetime import date
from pathlib import Path
from typing import get_args

import pytest

from app import core, rules, settings
from app.schemas import IncidentType, Language, Stage, Urgency, UserRole
from tests.test_chat import client, clock  # noqa: F401

ROOT = Path(__file__).parent.parent
GUIDE = (ROOT / "docs" / "API_GUIDE.md").read_text(encoding="utf-8")
PAGE = (ROOT / "examples" / "test_client.html").read_text(encoding="utf-8")
FETCH = re.compile(
    r'fetch\("http://127\.0\.0\.1:8000(?P<path>/v1/\w+)".*?JSON\.stringify\((?P<body>\{.*?\})\)\n\}\);.*?```'
    r"(?:(?!```).)*?<!-- check: (?P<kind>answer|part of the answer) -->\n```json\n(?P<answer>.*?)\n```",
    re.S,
)
GET = re.compile(r"<!-- check: GET (?P<path>\S+) -->\n```json\n(?P<answer>.*?)\n```", re.S)
EXAMPLES = [match.groupdict() for match in FETCH.finditer(GUIDE)]


def is_part_of(part, whole):
    if isinstance(part, dict):
        return all(key in whole and is_part_of(value, whole[key]) for key, value in part.items())
    if isinstance(part, list):
        return len(part) == len(whole) and all(map(is_part_of, part, whole))
    return part == whole


def test_every_example_is_checked():
    assert GUIDE.count("await fetch(") == len(EXAMPLES) == 6
    incidents = {json.loads(e["answer"]).get("incident_type") for e in EXAMPLES if e["path"] == "/v1/chat"}
    assert incidents == set(get_args(IncidentType)) - {"unknown"}


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda e: json.loads(e["body"])["message"])
def test_fetch_examples(example, monkeypatch):
    monkeypatch.setattr(core, "_today", lambda: date(2026, 12, 23))
    response = client.post(example["path"], json=json.loads(example["body"]))
    assert response.status_code == 200
    answer, expected = response.json(), json.loads(example["answer"])
    if "session_id" in expected:
        expected["session_id"] = answer["session_id"]
    assert is_part_of(expected, answer)
    if example["kind"] == "answer":
        assert expected == answer


@pytest.mark.parametrize("example", GET.finditer(GUIDE), ids=lambda match: match["path"])
def test_get_examples(example):
    assert client.get(example["path"]).json() == json.loads(example["answer"])


def test_error_example():
    shown = json.loads(re.search(r"<!-- check: error -->\n```json\n(.*?)\n```", GUIDE, re.S)[1])
    real = client.post("/v1/chat", json={}).json()
    shown["error"]["trace_id"] = real["error"]["trace_id"]
    assert real == shown


def test_every_allowed_value_is_listed():
    values = {value for kind in (IncidentType, Language, Stage, Urgency, UserRole) for value in get_args(kind)}
    signs = {*rules.ALL_SIGNS, rules.HARM_TO_OTHERS, rules.CHILD_ABUSE, rules.POSSIBLE_SELF_HARM, core.NOT_SAFE}
    assert not {value for value in values | signs if f"`{value}`" not in GUIDE}


def test_every_setting_and_error_is_listed():
    for field in fields(settings.Settings):
        assert f"`{field.name.upper()}`" in GUIDE
    for status in (400, 404, 405, 413, 429, 500):
        assert f"| {status} | `{core.error_for_status(status, 'x').error.code}`" in GUIDE


def test_every_endpoint_is_listed():
    for path, methods in client.get("/openapi.json").json()["paths"].items():
        for method in methods:
            assert f"`{method.upper()} {path}" in GUIDE


def test_the_test_page_is_safe():
    assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(", PAGE)
    assert "textContent" in PAGE
    assert not re.search(r"localStorage|sessionStorage|document\.cookie|console\.", PAGE)
    assert set(re.findall(r"https?://[^\s\"'`<]+", PAGE)) == {"http://127.0.0.1:8000"}
