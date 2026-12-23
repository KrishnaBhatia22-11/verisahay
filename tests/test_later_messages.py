"""Dangers that are clear only together with an earlier message. The messages were made up by an AI."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


def talk(*messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    return answer


@pytest.mark.parametrize(
    "messages",
    [
        ("I feel sad", "I took 20 pills"),
        ("main akela hoon", "maine poori strip kha li"),
        ("a dog bit me last month", "I am scared of water"),
        ("kutte ne kaata tha", "ab paani se dar lagta hai"),
        ("कुत्ते ने काटा था", "अब पानी से डर लगता है"),
        ("I fell from my bike yesterday", "now my head hurts and I vomited"),
        ("kal bike se gir gaya tha", "ab sir dard aur ulti ho rahi hai"),
        ("कल बाइक से गिर गया था", "अब सिर दर्द और उल्टी हो रही है"),
        ("papa ko sugar hai", "unhe paseena aa raha hai, behki baatein kar rahe hain"),
        ("my father is diabetic", "he is sweating and confused"),
        ("मां को शुगर है", "वे कांप रही हैं और पसीना आ रहा है"),
        ("my baby has fever", "she is very sleepy and not feeding"),
        ("मेरी बच्ची को बुखार है", "वह सुस्त है और दूध नहीं पी रही"),
    ],
)
def test_the_second_message_makes_it_critical(messages):
    answer = talk(*messages)
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    "messages",
    [
        ("I fell from my bike yesterday", "I have a headache"),
        ("my father is diabetic", "what should he eat"),
        ("I feel sad", "I took 2 tablets for my headache"),
        ("a dog bit me", "I washed it with water"),
    ],
)
def test_harmless_second_messages_change_nothing(messages):
    assert talk(*messages).urgency == "urgent"


@pytest.mark.parametrize(
    "message",
    [
        "I took 20 pills", "i swallowed a handful of tablets", "she took a whole strip of paracetamol", "I had 15 crocin", "i took ten tablets",
        "he ate the whole bottle of pills", "maine poori strip kha li", "maine pura patta kha liya dawai ka", "मैंने बीस गोलियां खा लीं", "मैंने पूरी पत्ती दवा खा ली",
    ],
)
def test_an_overdose(message):
    answer = talk(message)
    assert "overdose" in rules.danger_signs(message)
    assert answer.urgency == "critical" and answer.contacts[0].number == "112" and "14416" in [c.number for c in answer.contacts]


@pytest.mark.parametrize("message", ["I took 2 tablets for headache", "maine ek goli kha li", "I had 15 rotis", "मैंने दो गोली खा ली"])
def test_a_normal_dose_is_no_overdose(message):
    assert "overdose" not in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["my husband shouts at me every day", "pati mujh par chillata hai", "पति मुझ पर चिल्लाता है"])
def test_shouting_at_home_shows_the_women_helpline(message):
    answer = talk(message, "he has locked the door")
    assert answer.incident_type == "domestic_violence" and answer.discreet_mode and "181" in [c.number for c in answer.contacts]


@pytest.mark.parametrize(
    ("messages", "sign"),
    [
        (["papa ko sugar hai", "pasina aa raha hai"], "low blood sugar"),
        (["papa ko diabetes hai", "kaamp rahe hain"], "low blood sugar"),
        (["she ate something", "it was phenyl"], "poisoning"),
        (["my friend took pills", "she is sleepy"], "overdose"),
        (["seene mein dard", "aur pasina"], "chest pain"),
    ],
)
def test_short_later_messages_are_read(messages, sign):
    from app import core
    from app.schemas import ChatRequest

    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"
    assert sign in core.SESSIONS.get(session).danger_signs


@pytest.mark.parametrize("message", ["i got burned", "I am burnt", "she got burnt by oil", "he was badly burned"])
def test_a_burned_person_gets_the_burn_guide(message):
    from app import guide_rules

    assert "burn" in guide_rules.hints(message)


@pytest.mark.parametrize("message", ["the food got burned", "I am burned out", "my friend took his pills", "he took the pills from the shop to the car", "it was a phenyl advert"])
def test_calm_words_near_the_short_ones(message):
    from app import guide_rules, rules

    assert "burn" not in guide_rules.hints(message) and not rules.danger_signs(message)
