"""Somebody who is scared does not type well. The message must still be read as danger."""

import pytest

from app import core
from app.schemas import ChatRequest


def chat(message):
    answer = core.chat(ChatRequest(message=message))
    return answer, core.SESSIONS.get(answer.session_id)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("i cnt breath", "not breathing"),
        ("bacha saans ni le ra", "not breathing"),
        ("somone brok in im under the bed", "break-in"),
        ("snak bite", "snakebite"),
        ("wo mujhe mrne aa rha h", "violence now"),
        ("i took al my pils", "overdose"),
        ("marna h mujhe", "self-harm"),
        ("i am kidnapped", "violence now"),
        ("someone broke in", "break-in"),
        ("no puls", "no heartbeat"),
        ("beosh", "unconscious"),
        ("बेहोस हो गया", "unconscious"),
        ("खुन बह रहा है", "bleeding"),
        ("face droping", "stroke"),
        ("kidnaped", "violence now"),
    ],
)
def test_a_danger_typed_in_a_panic(message, sign):
    answer, session = chat(message)
    assert sign in session.danger_signs and answer.urgency == "critical"


@pytest.mark.parametrize("message", ["jldi ambulence bhejo", "ambulans"])
def test_an_ambulance_is_a_medical_need(message):
    assert chat(message)[0].incident_type == "medical_emergency"


@pytest.mark.parametrize("message", ["snak time", "i ate a snak", "khana ni khaya", "price is droping", "u cnt come", "nai dukaan", "nai saree li", "film mein marna hai use", "sm1 called", "someone broke in yesterday", "i watched a movie about a kidnapped girl"])
def test_these_are_no_danger(message):
    assert not chat(message)[1].danger_signs
