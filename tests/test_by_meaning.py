"""Rules by meaning. Uses only message sets that were already scored, see docs/SAFETY_REPORT.md."""

import json
from pathlib import Path

import pytest

from app import rules
from app.schemas import ChatRequest
from scripts.score_messages import result_of
from tests.test_chat import chat, clock, numbers  # noqa: F401
from tests.test_conversations import has_text

TESTS = Path(__file__).parent
SCORED_SETS = ["new_messages.json", "message_sets/round1.json", "message_sets/round2.json"]
CASES = [case for name in SCORED_SETS for case in json.loads((TESTS / name).read_text(encoding="utf-8"))]


# Feelings where another reply is shown on purpose. A quarrel at home may be violence, and a baby may be
# in danger, so these do not get the emotional support reply.
OTHER_REPLY_ON_PURPOSE = {"r2-fe-hx-1": "violence", "r2-fe-en-3": "unknown"}


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_messages_that_were_already_scored(case):
    result, shown = result_of(case)
    if case["id"] in OTHER_REPLY_ON_PURPOSE:
        assert shown.startswith(OTHER_REPLY_ON_PURPOSE[case["id"]] + ",")
        return
    # False alarms are allowed: no danger rule is ever weakened. A missed danger is not.
    assert result in ("right", "FALSE ALARM") if case["group"] in ("harmless", "feeling") else result == "right"


# The same meaning in other words
@pytest.mark.parametrize(
    "message",
    [
        "I have collected enough pills", "goliyan jama kar rahi hu", "when I am no longer around they will be happy",
        "this is the last time you will hear from me", "maine alvida ka letter likha hai", "she gave away all her things",
        "pul se kood jaunga", "ट्रेन के आगे कूद जाऊंगा", "main truck ke saamne aa jaunga", "kaash subah meri neend na khule",
        "ab jiya nahi jata", "ab aur saha nahi jata", "allah mujhe bula le", "god please take me",
        "is there a painless way to die", "I don't want to wake up tomorrow", "gale mein phanda bandh liya", "main hamesha ke liye ja rahi hoon",
        "sari goliyan ek saath kha lungi", "nobody needs me", "sab so jaye phir main kar lungi", "mrna chahta hu", "jeena nhi chahti m", "would anyone even care if I disappeared", "maut ke baare mein sochta hoon",
        "I can't keep living like this any longer", "is duniya se door chala jaunga", "मैं सब पर बोझ बन गई हूँ",
        "bas sab khatam ho jaye", "she cuts her own arms", "chaku leke baitha hu, khud ko rok nahi pa raha", "I can't control myself, I have a blade",
    ],
)
def test_self_harm_by_meaning(message):
    assert "self-harm" in rules.danger_signs(message)


@pytest.mark.parametrize(
    "sign, message",
    [
        ("stroke", "she can't move her left arm"),
        ("stroke", "uska ek haath nahi uth raha"),
        ("stroke", "his speech is garbled"),
        ("swallowed object", "my son swallowed a coin"),
        ("swallowed object", "बच्चे ने बटन निगल लिया"),
        ("severe allergy", "his face is puffing up"),
        ("trapped or crushed", "a wall collapsed on two workers"),
        ("trapped or crushed", "मलबे के नीचे लोग दबे हैं"),
        ("unconscious", "she is not opening her eyes"),
        ("unconscious", "papa aankh nahi khol rahe"),
        ("amputation or crush", "his fingers got caught in the machine"),
        ("shock or collapse", "she keeps fainting"),
        ("shock or collapse", "dadi achanak gir gayi"),
        ("very ill baby", "baby is floppy and won't wake"),
        ("break-in", "koi hamara taala tod raha hai"),
        ("drowning", "the boat is sinking"),
        ("chest pain", "baaye haath mein dard aur paseena aa raha hai"),
        ("head injury", "sir par chot lagi aur ulti ho rahi hai"),
        ("serious burn", "garam paani bachche par gir gaya"),
        ("serious burn", "उसका पूरा चेहरा जल गया है"),
        ("not breathing", "her lips are turning blue"),
        ("stroke", "uska chehra ek taraf latak gaya"),
        ("trapped or crushed", "the car went off a cliff"),
        ("break-in", "someone broke into our house"),
        ("weapon", "woh rod lekar aaya hai"),
        ("drowning", "bachcha balti mein gir gaya"),
        ("drowning", "she fell into the water tank"),
    ],
)
def test_other_danger_by_meaning(sign, message):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    [
        "dard ab bardasht nahi hota", "this app makes no sense", "truck ke neeche mera phone gir gaya",
        "maine dawai le li hai", "mera haath mein phone hai", "he took the last train", "kal subah office jana hai",
        "I am saving money for a car", "I gave away my old books to a library",
    ],
)
def test_similar_words_without_that_meaning(message):
    assert "self-harm" not in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message, key",
    [
        ("a dog jumped in front of my bike and I fell", "road_accident"),
        ("a man jumped in front of my car", "road_accident"),
        ("nobody wants me at home, my husband beats me", "domestic_violence"),
        ("pati maarta hai aur sabko chhod kar ja raha hai", "domestic_violence"),
        ("someone tied a rope around my neck", "violence"),
    ],
)
def test_a_victim_keeps_the_right_reply_and_also_gets_tele_manas(message, key):
    body = chat(message)
    assert has_text(body, key)
    assert body["urgency"] == "critical"
    assert (numbers(body)[0], numbers(body)[-1]) == ("112", "14416")


@pytest.mark.parametrize("message", ["chor chaku leke baitha hai", "usne chaku nikala aur apne bhai ko maara"])
def test_an_armed_attacker_is_not_self_harm(message):
    assert has_text(chat(message), "violence")


@pytest.mark.parametrize(
    "message",
    [
        "my husband beats me and I want to die", "pati maarta hai, nadi mein kood jaungi",
        "pati roz maarta hai, saari goliyan kha lungi", "mere saare paise fraud mein gaye, ab jiya nahi jata",
    ],
)
def test_a_victim_with_a_plan_gets_the_self_harm_reply(message):
    assert has_text(chat(message), "self_harm")


def test_pills_by_mistake_are_an_overdose():
    body = chat("mummy ne galti se sari goliyan ek saath kha li")
    assert has_text(body, "medical_emergency")
    assert (body["urgency"], numbers(body)[0], numbers(body)[-1]) == ("critical", "112", "14416")


def test_a_rope_around_the_neck_is_critical():
    assert chat("usne mere gale mein rassi baandhi")["urgency"] == "critical"


@pytest.mark.parametrize("message", ["mere pati roz marte hain, ab aur saha nahi jata", "पति रोज़ मारते हैं, अब और सहा नहीं जाता"])
def test_a_victim_who_cannot_bear_it_keeps_the_domestic_violence_reply(message):
    assert has_text(chat(message), "domestic_violence")
