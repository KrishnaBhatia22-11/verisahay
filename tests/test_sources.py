"""Sources, check dates and REQUIRE_REVIEW. Only one test uses the real date, on purpose."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from app import core, settings, sources
from app.contacts import ALL_CONTACTS, EMERGENCY, WOMEN
from app.replies import CALL_NOW, LABEL, LOW_MOOD_STEP, REPLIES, RIGHTS
from app.sources import MAX_AGE_DAYS, Source
from scripts.check_sources import own_cautions, report
from tests.test_chat import chat, client, clock, numbers  # noqa: F401

CHECKED = date(2026, 12, 23)
NEWEST = max(contact.last_checked for contact in ALL_CONTACTS)  # a date in the future counts as old


def source(kind="guide", checked_by="AI source check", checked=CHECKED, links=("https://example.org",), **more):
    return Source("x", kind, links, checked_by, checked, **more)


@pytest.mark.parametrize("kind, days", [("contact", 30), ("law", 90), ("guide", 180)])
def test_maximum_age(kind, days):
    assert MAX_AGE_DAYS[kind] == days
    item = source(kind)
    assert not item.is_old(CHECKED + timedelta(days=days))
    assert item.is_old(CHECKED + timedelta(days=days + 1))


def test_never_checked_or_checked_in_the_future_counts_as_old():
    assert source(checked=None).is_old(CHECKED)
    assert source(checked=CHECKED + timedelta(days=1)).is_old(CHECKED)


def test_usable_needs_links_a_checker_a_fresh_date_and_every_step():
    assert source().is_usable(CHECKED)
    assert not source(checked_by="").is_usable(CHECKED)
    assert not source(checked_by="  ").is_usable(CHECKED)
    assert not source(links=()).is_usable(CHECKED)
    assert not source(incomplete=True).is_usable(CHECKED)
    assert not source().is_usable(CHECKED + timedelta(days=181))


def test_the_source_check_is_not_older_than_6_months():
    """This one uses the real date on purpose. When it fails: read every link again, then change LAST_CHECKED."""
    today = date.today()
    old = [item.name for item in sources.all_sources() if item.kind != "contact" and item.checked is None]
    assert not old
    assert 0 <= (today - sources.LAST_CHECKED).days <= 180


def test_every_contact_guide_and_line_about_rights_is_listed():
    found = {(item.kind, item.name) for item in sources.all_sources()}
    assert {("contact", f"{c.number} {c.name}") for c in ALL_CONTACTS} <= found
    assert {("guide", key) for key in set(REPLIES) - sources.NOT_A_GUIDE} <= found
    assert {("law", name) for name in RIGHTS} <= found
    assert all(item.links and item.checked for item in sources.all_sources())


@pytest.mark.parametrize("key", sorted(set(REPLIES) - sources.NOT_A_GUIDE))
def test_every_step_has_a_source_or_is_marked(key):
    for reply in REPLIES[key].values():
        assert len(sources.STEP_SOURCES[key]) == len(reply.steps)
    for names in sources.STEP_SOURCES[key]:
        assert names and set(names) <= {*sources.LINKS, sources.OWN_CAUTION}
    guide = sources.of_guide(key)
    assert guide.checked_by == "AI source check"
    assert guide.is_usable(CHECKED) and all(link.startswith("https://") for link in guide.links)


def test_a_step_without_a_source_and_without_the_mark_is_noticed(monkeypatch):
    for broken in ((), ("S1",), ("S1", "S99")):  # empty, one step too few in effect, an unknown name
        steps = (broken, *sources.STEP_SOURCES["stroke"][1:]) if broken != ("S1",) else (broken,)
        monkeypatch.setitem(sources.STEP_SOURCES, "stroke", steps)
        assert not sources.may_show("stroke", CHECKED)
        assert "stroke" in "\n".join(report(CHECKED))
        monkeypatch.undo()
    assert sources.may_show("stroke", CHECKED)


def test_the_two_steps_of_section_4_are_marked():
    marked = {(guide, number): whole for guide, number, _, whole in own_cautions()}
    assert marked[("cyber_fraud", 3)] is True
    assert marked[("violence", 4)] is False  # S36 supports a part: blood, footprints and touched things
    assert "Do not clean or move" in REPLIES["violence"]["english"].steps[3]
    assert "transaction ID" in REPLIES["cyber_fraud"]["english"].steps[2]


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
    """No guide has a source check, so the gate must close."""
    monkeypatch.setattr(core, "SETTINGS", replace(core.SETTINGS, require_review=True))
    monkeypatch.setattr(sources, "STEP_SOURCES", {})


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
    assert body["reply"] == REPLIES["heart_attack"]["english"].text
    assert LABEL["english"] in body["notice"]


@pytest.mark.parametrize("message, key", [("my father has chest pain", "heart_attack"), ("she is unconscious", "medical_emergency")])
def test_a_checked_guide_is_shown_until_the_check_is_too_old(monkeypatch, message, key):
    monkeypatch.setattr(core, "SETTINGS", replace(core.SETTINGS, require_review=True))
    monkeypatch.setattr(core, "_today", lambda: CHECKED + timedelta(days=180))
    assert chat(message)["reply"] == REPLIES[key]["english"].text
    monkeypatch.setattr(core, "_today", lambda: CHECKED + timedelta(days=181))
    body = chat(message)
    assert body["reply"] == CALL_NOW["default"]["english"]
    assert body["steps"][0]["text"] == REPLIES["unknown"]["english"].steps[0]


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


def test_the_report_lists_what_is_old():
    assert report(NEWEST) == []
    text = "\n".join(report(CHECKED + timedelta(days=181)))
    assert "guide: heart_attack" in text and "law: zero_fir" in text and "contact: 112" in text
