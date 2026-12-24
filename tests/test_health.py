import json

import pytest
from fastapi.testclient import TestClient

from app import ai, core
from app.main import app
from app.settings import Settings
from tests.ai_fakes import answer, guard

client = TestClient(app)


def test_health():
    response = client.get("/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "mock", "schema_version": "1.1", "ai_available": False}


def test_health_says_that_the_ai_is_connected(monkeypatch):
    monkeypatch.setattr(core, "AI", guard(answer()))
    assert client.get("/v1/health").json() == {"status": "ok", "mode": "mock", "schema_version": "1.1", "ai_available": True}


@pytest.mark.parametrize(
    "settings",
    [
        Settings(),
        Settings(use_ai=True),  # no key
        Settings(gemini_api_key="made-up-key-for-tests-only"),  # not switched on
    ],
    ids=["off", "no key", "only a key"],
)
def test_health_never_says_why_the_ai_is_off(monkeypatch, settings):
    monkeypatch.setattr(core, "SETTINGS", settings)
    monkeypatch.setattr(core, "AI", ai.connect(settings))
    found = client.get("/v1/health")
    assert found.json() == {"status": "ok", "mode": "mock", "schema_version": "1.1", "ai_available": False}


def test_health_shows_no_model_and_no_key(monkeypatch):
    settings = Settings(use_ai=True, gemini_api_key="made-up-key-for-tests-only")
    monkeypatch.setattr(core, "AI", ai.connect(settings))  # connecting makes no call
    text = json.dumps(client.get("/v1/health").json())
    assert '"ai_available": true' in text and "gemini" not in text and settings.gemini_api_key not in text
