"""After an accident or an attack, somebody who is not awake or not breathing needs the breathing steps first."""

import pytest

from app import core
from app.replies import REPLIES
from app.schemas import ChatRequest
from app.sources import LINKS

ACCIDENT = {
    "english": "There was a bike accident and he is bleeding a lot.",
    "hindi": "सड़क पर बाइक का एक्सीडेंट हुआ है और उसका बहुत खून बह रहा है।",
    "hinglish": "Bike ka accident hua hai aur uska bahut khoon beh raha hai.",
}
CHEST_PAIN = {
    "english": "My father has chest pain",
    "hindi": "मेरे पिता के सीने में दर्द है",
    "hinglish": "Mere papa ke seene mein dard hai",
}


def talk(*messages, language=None):
    answer = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=answer and answer.session_id, language=language))
    return answer


def breathing(language):
    """Check, and tell 112. The same two steps as in the general medical guide."""
    return list(REPLIES["medical_emergency"][language].steps[1:3])


def texts(answer):
    return [step.text for step in answer.steps]


@pytest.mark.parametrize(
    "language, later",
    [
        ("english", "No"), ("english", "he is not breathing"), ("english", "he is unconscious"),
        ("hindi", "नहीं"), ("hindi", "वह सांस नहीं ले रहा है"), ("hinglish", "nahi"), ("hinglish", "saans nahi le raha"),
    ],
)
def test_no_to_awake_and_breathing_shows_the_breathing_steps(language, later):
    answer = talk(ACCIDENT[language], later, language=language)
    steps, road = texts(answer), REPLIES["road_accident"][language].steps
    assert answer.urgency == "critical"
    # 112, own safety, breathing, and only then the bleeding. Nothing of the accident guide is lost.
    assert steps[:6] == [road[0], road[1], *breathing(language), road[2], road[3]]
    assert answer.reply == REPLIES["medical_emergency"][language].text
    assert LINKS["S18"] in answer.sources


@pytest.mark.parametrize("message", ["Bike accident, he is not breathing", "A car hit my brother, he is unconscious and bleeding"])
def test_it_also_works_in_the_first_message(message):
    assert texts(talk(message))[2:4] == breathing("english")


@pytest.mark.parametrize("later", ["Yes", "He is awake and breathing", "I do not know what to do"])
def test_otherwise_the_accident_guide_stays(later):
    steps = texts(talk(ACCIDENT["english"], later))
    assert steps[:4] == list(REPLIES["road_accident"]["english"].steps)


def test_a_glass_in_the_wound_keeps_its_own_step():
    steps = texts(talk("Bike accident, glass is stuck in his leg and he is bleeding", "he is not breathing"))
    assert steps[2:4] == breathing("english")
    assert core.STUCK_STEP["english"] in steps and REPLIES["road_accident"]["english"].steps[2] not in steps


def test_the_user_is_never_told_to_check_their_own_breathing():
    steps = texts(talk("I had a bike accident and I am bleeding a lot", "no"))
    assert not set(breathing("english")) & set(steps)


def test_after_an_attack_the_safe_place_stays_first():
    answer = talk("Someone stabbed my friend, he is bleeding", "he is not breathing")
    violence = REPLIES["violence"]["english"].steps
    assert texts(answer)[:6] == [violence[0], violence[1], *breathing("english"), violence[2], violence[3]]
    assert answer.reply == REPLIES["violence"]["english"].text


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
def test_ambulance_numbers_are_108_and_then_102(language):
    for message in (ACCIDENT[language], CHEST_PAIN[language]):
        assert [contact.number for contact in talk(message).contacts][:3] == ["112", "108", "102"]


def test_108_says_that_it_may_not_work_everywhere():
    contact = next(contact for contact in core.find_contacts().contacts if contact.number == "108")
    assert "may not work in every state" in contact.use_for and contact.source.startswith("https://nhm.gov.in/")


def test_violence_at_home_keeps_its_own_first_steps():
    home = REPLIES["domestic_violence"]["english"].steps
    answer = talk("My husband hit my sister, she is not breathing")
    assert texts(answer)[:4] == [home[0], home[1], *breathing("english")] and answer.discreet_mode
    bleeding = texts(talk("My husband hit my sister, she is bleeding a lot and not breathing"))
    assert bleeding[2:5] == [*breathing("english"), core.BLEEDING_STEP["english"]]


def test_a_user_who_cannot_breathe_is_not_told_to_check_somebody_else():
    answer = talk("I had a bike accident and I can't breathe")
    assert answer.urgency == "critical" and "not breathing" in core.triage(ChatRequest(message="I had a bike accident and I can't breathe")).danger_signs
    assert not set(breathing("english")) & set(texts(answer))
