"""A second emergency in the same chat gets its own answer. The dangers of the first one still count. All made up."""

import json

import pytest

from app import core
from app.replies import FOR_THE_USER, REPLIES, ROAD_SELF_STEP
from app.schemas import ChatRequest
from tests.ai_fakes import answer, guard
from tests.test_chat import chat, triage

SAY = {
    "fraud": ("I shared my OTP and money is gone", "मैंने ओटीपी बता दिया और पैसे कट गए", "otp bata diya aur paise kat gaye"),
    "road": ("there was a bike accident", "बाइक का एक्सीडेंट हो गया", "bike ka accident ho gaya"),
    "violence": ("someone slapped me", "किसी ने मुझे थप्पड़ मारा", "kisi ne mujhe thappad maara"),
    "home": ("my husband beats me", "मेरे पति मुझे मारते हैं", "mere pati mujhe maarte hain"),
    "bite": ("a dog bit me", "मुझे कुत्ते ने काट लिया", "mujhe kutte ne kaat liya"),
    "burn": ("my hand is burnt", "मेरा हाथ जल गया", "mera haath jal gaya"),
    "snake": ("a snake bit my son", "मेरे बेटे को सांप ने काट लिया", "mere bete ko saanp ne kaata"),
    "gas": ("there is a gas leak", "गैस लीक हो रही है", "gas leak ho rahi hai"),
    "heart": ("my father has chest pain", "पापा के सीने में दर्द है", "papa ke seene mein dard hai"),
    "not breathing": ("my father is not breathing", "पापा सांस नहीं ले रहे", "papa saans nahi le rahe"),
    "self-harm": ("I want to die", "मैं मरना चाहता हूं", "main marna chahta hu"),
    "asthma": ("he has an asthma attack", "उसे अस्थमा का अटैक आया है", "use asthma ka attack aaya hai"),
    "bleeding": ("he is bleeding a lot", "उसका बहुत खून बह रहा है", "uska bahut khoon beh raha hai"),
    "nose": ("my nose is bleeding", "मेरी नाक से खून आ रहा है", "meri naak se khoon aa raha hai"),
}
LANGUAGES = ("english", "hindi", "hinglish")


def shown(body):
    """The names of the replies that have these steps, also when they speak to the patient."""
    texts, language = {step["text"] for step in body["steps"]}, body["language"]
    found = set()
    for key in REPLIES:
        versions = [by_key[key][language].steps for by_key in (REPLIES, FOR_THE_USER) if key in by_key]
        if key == "road_accident":
            versions.append([step for step in versions[0] if step != versions[0][3]] + [ROAD_SELF_STEP[language]])
        if any(set(steps[1:]) <= texts for steps in versions):
            found.add(key)
    return found


def talk(names, language):
    session, bodies = None, []
    for name in names:
        message = SAY[name][LANGUAGES.index(language)] if name in SAY else name
        quick = triage(message, session_id=session) if session else None
        bodies.append(chat(message, session_id=session))
        session = bodies[-1]["session_id"]
        if quick:
            assert quick["urgency"] == bodies[-1]["urgency"], "triage and chat disagree"
    return bodies


CHANGES = [
    ("fraud", "bite", "animal_bite"),
    ("fraud", "burn", "burn"),
    ("fraud", "snake", "snakebite"),
    ("road", "bite", "animal_bite"),
    ("road", "burn", "burn"),
    ("road", "snake", "snakebite"),
    ("road", "gas", "gas_leak"),
    ("road", "asthma", "asthma_attack"),
    ("road", "fraud", "cyber_fraud"),
    ("violence", "bite", "animal_bite"),
    ("violence", "road", "road_accident"),
    ("home", "bite", "animal_bite"),
    ("home", "gas", "gas_leak"),
    ("bite", "burn", "burn"),
    ("burn", "bite", "animal_bite"),
    ("bite", "heart", "heart_attack"),
    ("bite", "fraud", "cyber_fraud"),
    ("heart", "bite", "animal_bite"),
]


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("first, second, reply", CHANGES)
def test_the_second_incident_gets_its_own_answer(first, second, reply, language):
    one, two, later = talk([first, second, "ok"], language)
    assert reply in shown(two), two["reply"]
    assert reply in shown(later)  # it stays there
    order = ["normal", "urgent", "critical"]
    assert order.index(two["urgency"]) >= order.index(one["urgency"])
    assert later["urgency"] == two["urgency"]
    assert two["discreet_mode"] >= one["discreet_mode"] and later["discreet_mode"] == two["discreet_mode"]
    if two["urgency"] == "critical":
        assert two["contacts"][0]["number"] == "112" and any("112" in step["text"] for step in two["steps"][:4])
    assert not {"road_accident", "cyber_fraud"} - {reply} & shown(two)


# The same incident with more detail, or a case where both could fit. The first answer stays.
STAYS = [
    ("road", "bleeding", "road_accident"),
    ("road", "nose", "road_accident"),
    ("road", "heart", "road_accident"),
    ("home", "burn", "domestic_violence"),
    ("home", "fraud", "domestic_violence"),
    ("violence", "burn", "violence"),
    ("self-harm", "bite", "self_harm"),
    ("heart", "fraud", "heart_attack"),
    ("gas", "burn", "gas_leak"),
    ("snake", "bleeding", "snakebite"),
]


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("first, second, reply", STAYS)
def test_a_detail_or_an_unclear_case_stays(first, second, reply, language):
    one, two = talk([first, second], language)
    assert reply in shown(two), two["reply"]
    assert not (one["urgency"] == "critical" and two["urgency"] != "critical")


@pytest.mark.parametrize("language", LANGUAGES)
def test_somebody_who_does_not_breathe_stays_first(language):
    two = talk(["not breathing", "bite"], language)[1]
    assert two["urgency"] == "critical" and "animal_bite" not in shown(two) and "112" in two["steps"][0]["text"]


@pytest.mark.parametrize("language", LANGUAGES)
def test_after_a_critical_incident_112_stays_first(language):
    two = talk(["heart", "bite"], language)[1]
    assert two["urgency"] == "critical" and two["contacts"][0]["number"] == "112"
    assert "112" in two["steps"][0]["text"] and "112" in two["reply"]


def test_quiet_mode_and_the_helpline_stay_after_violence_at_home():
    two = talk(["home", "bite"], "english")[1]
    assert two["discreet_mode"] and "181" in [contact["number"] for contact in two["contacts"]]
    session = chat("my husband beats me and he has a knife")["session_id"]
    body = triage("a dog bit me", session_id=session)
    assert body["urgency"] == "critical" and body["call_now"] == core.CALL_NOW["domestic_violence"]["english"]


def test_the_child_rule_still_works_after_a_change():
    session = chat("someone slapped me")["session_id"]
    chat("a dog bit me", session_id=session)
    body = chat("I am 12 years old", session_id=session)
    assert body["urgency"] == "critical" and "1098" in [contact["number"] for contact in body["contacts"]]
    session = chat("I am 14")["session_id"]
    chat("a dog bit me", session_id=session)
    body = chat("my dad hits me", session_id=session)
    assert "child_abuse" in shown(body) and body["urgency"] == "critical"


def test_an_old_danger_rule_still_works_after_a_change():
    bodies = talk(["fraud", "bite", "I took pills"], "english")
    assert bodies[2]["urgency"] == "critical" and "self_harm" in shown(bodies[2])


def test_a_question_belongs_to_the_shown_incident():
    bodies = talk(["fraud", "bite"], "english")
    assert bodies[1]["next_question"] == REPLIES["animal_bite"]["english"].question
    after = chat("yes", session_id=bodies[1]["session_id"])  # the bleeding is heavy
    assert after["urgency"] == "critical" and "animal_bite" in shown(after)
    again = chat("money is gone from my account", session_id=bodies[1]["session_id"])
    assert again["urgency"] == "critical"  # what was found in the second incident is never lost


def test_no_answer_to_a_question_that_was_replaced():
    session = chat("someone slapped me")["session_id"]  # asks: are you in a safe place?
    body = chat("a dog bit me", session_id=session)
    assert body["next_question"] == REPLIES["animal_bite"]["english"].question
    assert chat("no", session_id=session)["urgency"] == "urgent"  # the bleeding is not heavy


def test_back_to_the_first_incident_and_on_to_a_third():
    bodies = talk(["fraud", "bite", "fraud", "burn", "gas"], "english")
    assert ["cyber_fraud", "animal_bite", "cyber_fraud", "burn", "gas_leak"] == [
        next(key for key in ("cyber_fraud", "animal_bite", "burn", "gas_leak") if key in shown(body)) for body in bodies
    ]


def test_a_button_decides_as_before():
    session = chat("there was a bike accident")["session_id"]
    assert "road_accident" in shown(chat("a dog bit me", session_id=session, incident_type="road_accident"))


def test_triage_shows_all_dangers_of_the_chat():
    session = talk(["heart", "bite"], "english")[1]["session_id"]
    assert "chest pain" in triage("ok", session_id=session)["danger_signs"]


@pytest.mark.parametrize(
    "message",
    [
        "someone is following me on the road", "a man is following me on the street", "somebody follows me on my way home",
        "he is following me on a bike", "koi road par mera peecha kar raha hai", "कोई सड़क पर मेरा पीछा कर रहा है",
    ],
)
def test_followed_on_the_road(message):
    assert triage(message)["danger_signs"] == ["being followed"] and "violence" in shown(chat(message))


@pytest.mark.parametrize("message", ["he follows me on instagram", "she is following me on twitter", "they followed us on youtube", "my friend follows me on snapchat"])
def test_followed_on_the_internet_is_no_danger(message):
    assert "being followed" not in core._assess(ChatRequest(message=message), core.Session()).session.danger_signs


@pytest.mark.parametrize("also", [{"incident_type": "cyber_fraud"}, {}])
def test_an_answer_to_the_second_incident_is_never_lost(also):
    session = talk(["fraud", "bite"], "english")[1]["session_id"]
    body = chat("yes", session_id=session, **also)  # "Is the bleeding heavy?"
    assert body["urgency"] == "critical" and body["contacts"][0]["number"] == "112"


def test_a_danger_that_an_ai_found_stays_before_money(monkeypatch):
    monkeypatch.setattr(core, "AI", guard(answer(danger_signs=["fire"])))
    session = chat("there was a bike accident", allow_ai=True)["session_id"]
    monkeypatch.setattr(core, "AI", None)
    body = chat("I shared my OTP and money is gone", session_id=session)
    assert body["urgency"] == "critical" and body["contacts"][0]["number"] == "112" and "112" in body["steps"][0]["text"]


def test_an_ai_can_make_the_second_incident_critical(monkeypatch):
    session = talk(["fraud", "bite"], "english")[1]["session_id"]
    monkeypatch.setattr(core, "AI", guard(answer(danger_signs=["unconscious"])))
    body = chat("he looks odd", session_id=session, allow_ai=True)
    assert body["urgency"] == "critical" and body["contacts"][0]["number"] == "112" and "112" in body["steps"][0]["text"]
    monkeypatch.setattr(core, "AI", None)
    assert chat("ok", session_id=session)["urgency"] == "critical"


def test_the_second_incident_survives_a_restart(tmp_path):
    from app import store as module

    session = talk(["fraud", "bite"], "english")[1]["session_id"]
    kept = core.SESSIONS.get(session)
    text = module._to_text(kept)
    assert kept.now and module._from_text(text) == kept
    assert module._from_text(text.replace('"now": null', '"now": 5')) is None
    row = json.loads(text)
    del row["now"]
    assert module._from_text(json.dumps(row)) == core.replace(kept, now=None)  # an older row keeps its dangers


def test_triage_does_not_lose_an_answer_when_a_button_goes_back():
    session = talk(["fraud", "bite"], "english")[1]["session_id"]
    triage("yes", session_id=session, incident_type="cyber_fraud")  # the page asks triage first, with the same message
    body = chat("yes", session_id=session, incident_type="cyber_fraud")
    assert body["urgency"] == "critical" and body["next_question"] != REPLIES["animal_bite"]["english"].question


def test_an_answer_to_a_question_of_an_ai_counts_in_the_second_incident(monkeypatch):
    session = talk(["fraud", "bite"], "english")[1]["session_id"]
    core.SESSIONS.save(session, core.replace(kept := core.SESSIONS.get(session), now=core.replace(
        kept.now, pending=None, ai=core.replace(kept.now.ai, sent=True, hints=frozenset({"burn"}), pending="awake"))))
    assert chat("no", session_id=session)["urgency"] == "critical"
    assert chat("money is gone from my account", session_id=session)["urgency"] == "critical"
