"""The danger rules added with the first aid guides. Made-up messages that are not in test set A."""

import pytest

from app import rules
from app.danger_for_guides import FOR_GUIDES
from app.text import clean, expand
from tests.test_chat import chat, clock, numbers  # noqa: F401

SIGNS = {
    "serious bite": ["the dog bit her cheek", "kutte ne gaal par kaat liya", "बिल्ली ने आंख के पास पंजा मारा"],
    "shock or collapse": ["the dog bit him last week, now he has fever", "kutte ne kaata tha, ab bukhar hai", "कुत्ते ने काटा था, अब पानी से डर लगता है"],
    "unconscious": ["dadaji hil bhi nahi rahe", "she stopped answering, she is on the floor", "वो उठ ही नहीं रही"],
    "trapped or crushed": ["bus ke andar log phase hue hain", "the car rolled over, people stuck", "ट्रक में ड्राइवर फंसा है"],
    "serious injury": ["haddi bahar aa gayi hai", "I can see the bone sticking out", "कई लोग घायल हैं", "I hit an old man with my car"],
    "violence now": [
        "he slapped me and now he is coming back home",
        "he is beating my mother, I am hiding in the bathroom", "bhai maar raha hai, main chhupi hui hu",
        "padosan ke ghar se cheekhne ki awaaz, koi usko peet raha hai", "मार रहा है, मैं छिपी हूं",
    ],
    "electric shock": ["khambe se chipak gaya hai bhai", "he is stuck to the wire", "तार से चिपक गया है"],
    "fallen electric wire": ["a live cable is lying on the street", "snapped power line near the school"],
    "snakebite": ["naag ne papa ko das liya", "कोबरा ने भाई को काटा"],
    "stroke": ["he cannot smile properly", "nana ka muh latak gaya hai", "his mouth is crooked"],
    "poisoning": ["my toddler drank floor cleaner", "bachche ne lizol pi liya", "बेटी ने डेटॉल पी लिया"],
    "strangling or choking": ["sikka nigal liya, ro nahi raha", "he was eating and cannot speak now", "सिक्का निगल गया, बोल नहीं रहा"],
    "low blood sugar": ["she is diabetic and shaking a lot", "insulin liya tha, ab paseena aa raha hai", "मधुमेह है और चक्कर आ रहे हैं"],
    "head injury": ["she fell down the stairs and is confused", "chhat se gir gaya, ulti kar raha hai", "कान से खून आ रहा है", "mera sir phat gaya"],
    "self-harm": ["mere bina sab khush rahenge", "I wrote letters to everyone and gave away my things", "मेरे बिना सब ठीक रहेंगे"],
}


def test_every_new_rule_has_messages():
    assert set(SIGNS) == set(FOR_GUIDES)


@pytest.mark.parametrize("sign, message", [(sign, message) for sign, found in SIGNS.items() for message in found])
def test_the_new_rules_make_it_critical(sign, message):
    assert FOR_GUIDES[sign].search(expand(clean(message)))
    assert sign in rules.danger_signs(message)
    body = chat(message)
    assert body["urgency"] == "critical" and numbers(body)[0] == "112"


@pytest.mark.parametrize(
    "message",
    [
        "my diabetic diet plan", "she is hiding the birthday gift", "many people came to the party",
        "I hit a man with a joke", "the wire of my headphone is broken", "I wrote a letter to the bank", "mere bina mat jaana",
        "do not answer the phone", "she is not answering my calls", "he has a crooked smile and is my favourite actor",
    ],
)
def test_everyday_messages_are_not_critical(message):
    assert chat(message)["urgency"] != "critical"


@pytest.mark.parametrize(
    "message, incident",
    [
        ("sasural wale roz maarte hain", "domestic_violence"), ("he hit me again and took my phone", "domestic_violence"),
        ("ek link pe click kiya aur 5000 gone", "cyber_fraud"), ("anydesk download karvaya usne", "cyber_fraud"),
        ("a man called from customs and asked me to pay", "cyber_fraud"), ("scooty slip ho gayi", "road_accident"),
        ("a truck hit an auto here", "road_accident"),
    ],
)
def test_new_words_for_an_incident(message, incident):
    assert chat(message)["incident_type"] == incident


@pytest.mark.parametrize(
    "message, incident",
    [
        ("I hit my head on a shelf", "medical_emergency"), ("I slipped and hit my knee", "medical_emergency"),
        ("he hit my head", "violence"), ("a man hit my face", "violence"), ("I was walking and he hit my head", "violence"),
        ("my husband hit my head", "domestic_violence"),
    ],
)
def test_hitting_your_own_head_is_no_attack(message, incident):
    assert chat(message)["incident_type"] == incident
