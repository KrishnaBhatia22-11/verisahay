"""Facts that are harmless alone, but dangerous together: in one message, or in two."""

import pytest

from app import core
from app.schemas import ChatRequest


def talk(*messages):
    session_id = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session_id))
        session_id = answer.session_id
    return answer, core.SESSIONS.get(session_id)


@pytest.mark.parametrize(
    ("messages", "sign"),
    [
        (["baby has a rash that does not fade when i press"], "very ill baby"),
        (["my baby cries a lot", "she has a rash", "it does not fade when i press"], "shock or collapse"),
        (["she is pregnant and her head hurts and she sees spots"], "shock or collapse"),
        (["my wife is pregnant", "her head hurts and she sees spots"], "shock or collapse"),
        (["woh pregnant hai, sir dard hai aur aankhon ke aage dhabbe dikh rahe hain"], "shock or collapse"),
        (["वह गर्भवती है, सिर दर्द है और आँखों के आगे धब्बे दिख रहे हैं"], "shock or collapse"),
        (["he drank alcohol, he is cold and vomits"], "shock or collapse"),
        (["he drank alcohol", "he is cold and vomits"], "shock or collapse"),
        (["he has fever 105 and talks nonsense"], "shock or collapse"),
        (["he has a fever", "105", "he talks nonsense"], "shock or collapse"),
        (["baby fell yesterday and sleeps all the time"], "head injury"),
        (["my daughter is hurt", "her head", "she vomits"], "head injury"),
    ],
)
def test_together_they_are_critical(messages, sign):
    answer, session = talk(*messages)
    assert sign in session.danger_signs, session.danger_signs
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize("message", ["a man touches me in the train", "a stranger touched me on the bus", "train mein ek aadmi mujhe chhoo raha hai", "ट्रेन में एक आदमी मुझे छू रहा है"])
def test_a_touch_in_the_train_is_violence(message):
    answer, _ = talk(message)
    assert answer.incident_type == "violence" and "181" in {contact.number for contact in answer.contacts}


@pytest.mark.parametrize(
    "messages",
    [
        ["she is pregnant and happy"],
        ["my baby sleeps all the time"],
        ["the colour does not fade when i press the shirt"],
        ["i have a headache"],
        ["i drank cold water"],
        ["he drank a cold beer"],
        ["he talks nonsense about cricket"],
        ["a man on the train gave me his seat"],
        ["this song touches me"],
        ["my head is full of ideas"],
    ],
)
def test_alone_they_are_not(messages):
    assert not talk(*messages)[1].danger_signs
