"""Disasters and threats that no rule knew. All messages are made up."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


@pytest.mark.parametrize(
    "message",
    [
        "earthquake",
        "earthquake people stuck",
        "landslide on our road",
        "flood and we are on the roof",
        "flood water is entering my house",
        "stampede at the temple",
        "bhukamp aa gaya",
        "baadh ka paani ghar mein aa gaya",
        "भूकंप आ रहा है",
        "घर में बाढ़ का पानी भर गया",
        "मेले में भगदड़ मच गई",
        "chlorine gas in the factory",
        "carbon monoxide alarm is ringing",
        "petrol leaking from the car",
        "zehreeli gas fail gayi",
        "ज़हरीली गैस फैल गई",
    ],
)
def test_a_disaster_is_critical_with_112_first(message):
    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical"
    assert "112" in answer.steps[0].text and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("my ex is outside my house", "being followed"),
        ("he won't let me go home", "violence now"),
        ("they are not letting me leave", "violence now"),
        ("drunk guy banging on my hotel room", "break-in"),
        ("someone is trying to open my car door", "break-in"),
        ("baby stopped kicking in my belly", "very ill baby"),
        ("his skin is grey and cold", "shock or collapse"),
    ],
)
def test_threats_and_bodies(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("he has my private pictures", "violence"),
        ("my brother is addicted and violent", "domestic_violence"),
        ("grandma cant swallow and is drooling", "medical_emergency"),
        ("he cant pee for a day and has pain", "medical_emergency"),
    ],
)
def test_the_kind_of_help(message, incident):
    assert rules.detect_incident(message) == incident


@pytest.mark.parametrize(
    "message",
    [
        "a flood of messages",
        "landslide victory in the election",
        "the earthquake movie was good",
        "chlorine in the swimming pool smells",
        "my ex is outside the city",
        "my mom won't let me go to the party",
        "the paint on the car is grey",
        "the baby stopped crying",
        "I need petrol for the car",
    ],
)
def test_calm_words_near_them(message):
    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("there is a wire in the flood water", "fallen electric wire"),
        ("paani mein bijli ka taar gira hai", "fallen electric wire"),
        ("my car is in the water and i am inside", "drowning"),
        ("car is sinking", "drowning"),
        ("i cannot swim and water is rising", "drowning"),
        ("he is stuck on the train track and a train is coming", "trapped or crushed"),
        ("my child put his finger in the socket", "electric shock"),
        ("electric fence shock", "electric shock"),
        ("he drank alcohol and took sleeping pills", "overdose"),
        ("he inhaled bleach and ammonia", "poisoning"),
        ("my son ate a mushroom from the garden", "poisoning"),
        ("my friend is drunk and vomiting while asleep", "unconscious"),
        ("he has a headache and stiff neck and is confused", "shock or collapse"),
    ],
)
def test_facts_from_the_seventh_round(message, sign):
    assert sign in rules.danger_signs(message)
    assert core.chat(ChatRequest(message=message)).urgency == "critical"


@pytest.mark.parametrize("message", ["i stepped on a rusty nail", "i got pricked by a needle in hospital garbage", "a fishhook in his cheek"])
def test_a_dirty_wound_is_medical(message):
    assert rules.detect_incident(message) == "medical_emergency"


@pytest.mark.parametrize("message", ["my car is near the water", "I ate mushroom soup", "the phone is in the socket", "the wire is in the box", "I drank water and took my pills", "the train is coming at five"])
def test_calm_words_near_the_seventh_round(message):
    assert not rules.danger_signs(message)
