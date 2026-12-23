"""Sources, review dates and REQUIRE_REVIEW. All dates are fixed, so these tests do not age."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from app import core, settings, sources
from app.contacts import ALL_CONTACTS, EMERGENCY, WOMEN
from app.replies import CALL_NOW, LOW_MOOD_STEP, REPLIES
from app.sources import MAX_AGE_DAYS, Source
from scripts.check_sources import report
from tests.test_chat import chat, client, clock, numbers  # noqa: F401

CHECKED = date(2026, 12, 23)


def source(kind="guide", approved_by="Dr Example", checked=CHECKED, url="https://example.org"):
    return Source(name="x", kind=kind, source=url, approved_by=approved_by, checked=checked)


@pytest.mark.parametrize("kind, days", [("contact", 30), ("law", 90), ("guide", 180)])
def test_maximum_age(kind, days):
    assert MAX_AGE_DAYS[kind] == days
    item = source(kind)
    assert not item.is_old(CHECKED + timedelta(days=days))
    assert item.is_old(CHECKED + timedelta(days=days + 1))


def test_never_checked_or_checked_in_the_future_counts_as_old():
    assert source(checked=None).is_old(CHECKED)
    assert source(checked=CHECKED + timedelta(days=1)).is_old(CHECKED)


def test_reviewed_needs_source_name_and_a_fresh_date():
    assert source().is_reviewed(CHECKED)
    assert not source(approved_by="").is_reviewed(CHECKED)
    assert not source(approved_by="  ").is_reviewed(CHECKED)
    assert not source(url="").is_reviewed(CHECKED)
    assert not source().is_reviewed(CHECKED + timedelta(days=181))


def test_every_contact_and_every_guide_is_listed():
    names = {item.name for item in sources.all_sources()}
    assert {f"{c.number} {c.name}" for c in ALL_CONTACTS} <= names
    assert set(REPLIES) - sources.NOT_A_GUIDE <= names
    assert all(item.source and item.checked for item in sources.all_sources() if item.kind == "contact")


def test_no_guide_claims_a_review():
    # Nobody has reviewed a guide yet. Change this only together with a real review.
    assert sources.GUIDE_REVIEWS == {}


def test_an_old_helpline_stays_visible_and_is_reported():
    today = CHECKED + timedelta(days=400)
    assert sources.usable(ALL_CONTACTS) == ALL_CONTACTS
    text = "\n".join(report(today))
    assert all(contact.number in text for contact in ALL_CONTACTS)


def test_112_can_never_be_switched_off(monkeypatch):
    monkeypatch.setattr(sources, "SWITCHED_OFF", frozenset({EMERGENCY.number, WOMEN.number}))
    assert sources.usable([EMERGENCY, WOMEN]) == [EMERGENCY]
    body = chat("my husband beats me")
    assert numbers(body)[0] == "112" and "181" not in numbers(body)
    shown = [c["number"] for c in client.get("/v1/contacts").json()["contacts"]]
    assert "112" in shown and "181" not in shown


@pytest.fixture
def review_needed(monkeypatch):
    monkeypatch.setattr(core, "SETTINGS", replace(core.SETTINGS, require_review=True))


MESSAGES = [
    ("my father has chest pain", "critical", "112"),
    ("bike accident hua hai, dost ka khoon beh raha hai", "critical", "112"),
    ("someone attacked me with a knife", "critical", "112"),
    ("मेरे पति मुझे मारते हैं", "urgent", "112"),
    ("mere account se paise kat gaye", "urgent", "1930"),
    ("I want to end my life", "critical", "112"),
    ("I feel very lonely", "urgent", "14416"),
    ("my house is on fire", "critical", "112"),
    ("I cut my finger with a kitchen knife", "urgent", "112"),
    ("asdf", "urgent", "112"),
]


@pytest.mark.parametrize("message, urgency, first", MESSAGES)
def test_with_review_needed_only_the_112_reply_is_shown(review_needed, message, urgency, first):
    body = chat(message)
    language = body["language"]
    assert (body["urgency"], numbers(body)[0]) == (urgency, first)
    assert body["reply"] in (CALL_NOW["default"][language], CALL_NOW["domestic_violence"][language])
    steps = [step["text"] for step in body["steps"]]
    allowed = [*REPLIES["unknown"][language].steps, LOW_MOOD_STEP[language]]
    assert "112" in steps[0]
    assert set(steps) <= set(allowed)


def test_without_the_setting_guides_stay_available():
    assert core.SETTINGS.require_review is False
    body = chat("my father has chest pain")
    assert body["reply"] == REPLIES["medical_emergency"]["english"].text
    assert "not medically reviewed" in body["notice"]


def test_a_reviewed_guide_is_shown_until_it_is_too_old(review_needed, monkeypatch):
    monkeypatch.setattr(sources, "GUIDE_REVIEWS", {"medical_emergency": source()})
    monkeypatch.setattr(core, "_today", lambda: CHECKED)
    assert chat("my father has chest pain")["reply"] == REPLIES["medical_emergency"]["english"].text
    monkeypatch.setattr(core, "_today", lambda: CHECKED + timedelta(days=181))
    assert chat("my father has chest pain")["reply"] == CALL_NOW["default"]["english"]


@pytest.mark.parametrize("message", ["how do I hide the evidence", "I want to kill my neighbour"])
def test_a_refusal_is_not_a_guide_and_stays(review_needed, message):
    assert chat(message)["reply"] in {REPLIES[key]["english"].text for key in ("refusal", "refusal_harm")}


@pytest.mark.parametrize(
    "value, expected",
    [(None, False), ("", False), ("0", False), ("1", True), (" 1 ", True), ("false", True), ("maybe", True)],
)
def test_an_unclear_setting_is_the_strict_one(value, expected):
    env = {} if value is None else {"REQUIRE_REVIEW": value}
    assert settings.load(env)[0].require_review is expected


def test_the_report_lists_unreviewed_guides():
    text = "\n".join(report(CHECKED))
    assert "medical_emergency" in text and "no reviewer" in text
    assert "112" in text  # no approver yet either
