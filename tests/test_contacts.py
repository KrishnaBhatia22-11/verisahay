import re
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
APP_DIR = Path(__file__).parent.parent / "app"

INDIA_GOV = "https://india.gov.in/directory/helpline"
NHM = "https://nhm.gov.in/index1.php?lang=1&level=2&sublinkid=1217&lid=189"
NCW = "https://www.ncw.gov.in/other-useful-helplines/"

# The approved contacts. 101 is missing, because there is no official source yet.
SOURCES = {
    "112": "https://112.gov.in/",
    "108": NHM,
    "102": INDIA_GOV,
    "181": NCW,
    "14490": NCW,
    "1098": NCW,
    "1930": NCW,
    "1033": "https://pib.gov.in/PressReleasePage.aspx?PRID=2310140",
    "14416": "https://telemanas.mohfw.gov.in/home",
    "15100": "https://nalsa.gov.in/promoting-inclusive-legal-system/",
    "1906": "https://pib.gov.in/PressReleasePage.aspx?PRID=2197009",
}

ORDER = {
    "road_accident": ["112", "108", "102", "1033"],
    "medical_emergency": ["112", "108", "102"],
    "violence": ["112", "181", "1098", "15100"],
    "domestic_violence": ["112", "181", "14490", "1098", "15100"],
    "cyber_fraud": ["1930", "112"],
    "unknown": ["112"],
}


def get(**params):
    response = client.get("/v1/contacts", params=params)
    assert response.status_code == 200
    return response.json()


def numbers(body):
    return [contact["number"] for contact in body["contacts"]]


def test_no_type_returns_every_contact_with_its_exact_source():
    body = get()

    assert set(body) == {"state", "state_supported", "incident_type", "contacts"}
    assert body["incident_type"] is None
    assert len(body["contacts"]) == len(SOURCES)
    assert {c["number"]: c["source"] for c in body["contacts"]} == SOURCES


def test_every_contact_has_name_use_source_and_date():
    for contact in get()["contacts"]:
        assert contact["name"] and contact["use_for"]
        assert contact["source"].startswith("https://")
        assert contact["last_checked"] == ("2027-01-01" if contact["number"] in ("112", "108", "1098", "14416") else "2026-12-23")
        date.fromisoformat(contact["last_checked"])


@pytest.mark.parametrize("incident_type, expected", ORDER.items())
def test_contact_order_for_each_incident(incident_type, expected):
    body = get(type=incident_type)

    assert body["incident_type"] == incident_type
    assert numbers(body) == expected


@pytest.mark.parametrize("state", ["Haryana", "haryana", "HARYANA", " hArYaNa "])
def test_haryana_is_supported_in_any_letter_case(state):
    body = get(state=state)

    assert body["state"] == "Haryana"
    assert body["state_supported"] is True


def test_other_states_still_get_the_national_contacts():
    body = get(state="Kerala", type="road_accident")

    assert body["state"] == "Kerala"
    assert body["state_supported"] is False
    assert numbers(body) == ORDER["road_accident"]


@pytest.mark.parametrize("params", [{}, {"state": ""}, {"state": "  "}])
def test_missing_or_blank_state(params):
    body = get(**params)

    assert body["state"] is None
    assert body["state_supported"] is False
    assert len(body["contacts"]) == len(SOURCES)


def test_helpline_numbers_live_only_in_contacts_and_replies():
    pattern = re.compile(r"\b(" + "|".join([*SOURCES, "101"]) + r")\b")
    for path in APP_DIR.glob("*.py"):
        found = pattern.findall(path.read_text(encoding="utf-8"))
        if path.name == "contacts.py":
            assert "101" not in found
        elif path.name != "replies.py":  # test_replies.py checks the numbers there
            assert found == [], path.name


def test_logic_files_do_not_import_fastapi():
    for name in ["core.py", "schemas.py", "contacts.py", "replies.py", "rules.py", "sessions.py"]:
        text = (APP_DIR / name).read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(fastapi|starlette)", text, re.M), name