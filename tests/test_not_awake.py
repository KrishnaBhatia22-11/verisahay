"""Somebody else who does not wake up needs "check breathing" first, also after a suicide attempt.

Before, "my father does not wake up" got "I am really glad you told me", because "not wake up" is also a sign of self-harm."""

import pytest

from app import core
from app.replies import REPLIES
from app.schemas import ChatRequest


def talk(*messages):
    session_id = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session_id))
        session_id = answer.session_id
    return answer, core.SESSIONS.get(session_id)


@pytest.mark.parametrize(
    "messages",
    [
        ["my father does not wake up"],
        ["he drank alcohol", "he does not wake up"],
        ["my father has diabetes", "he is sweating", "he does not wake up"],
        ["she took pills and does not wake up"],
        ["she tried to kill herself and is unconscious"],
        ["my friend wants to die", "he took pills", "he is not breathing"],
        ["she cut her wrist to die", "she fainted"],
        ["behen ne khudkushi ki koshish ki, woh behosh hai"],
        ["बहन ने आत्महत्या की कोशिश की, वह बेहोश है"],
    ],
)
def test_somebody_else_who_is_not_awake_gets_the_medical_steps(messages):
    answer, session = talk(*messages)
    steps = [step.text for step in answer.steps]
    assert set(REPLIES["medical_emergency"][answer.language].steps) <= set(steps), steps
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"
    if "self-harm" in session.danger_signs:
        assert "14416" in {contact.number for contact in answer.contacts}  # for the helper, and for later


@pytest.mark.parametrize(
    "message",
    ["i hope i do not wake up", "i do not want to wake up", "i want to die", "my friend wants to die", "i took pills to die", "i took poison to die", "maine marne ke liye goliyan kha li", "मैंने मरने के लिए गोलियाँ खा लीं", "she says she does not want to wake up"],
)
def test_the_reply_for_self_harm_stays(message):
    answer, session = talk(message)
    assert "self-harm" in session.danger_signs
    assert answer.reply == REPLIES["self_harm"][answer.language].text and answer.urgency == "critical"
