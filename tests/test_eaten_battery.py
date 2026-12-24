"""A button battery or a magnet inside a child is an emergency, whichever word says that it was swallowed."""

import pytest

from app import core
from app.schemas import ChatRequest


def chat(message):
    answer = core.chat(ChatRequest(message=message))
    return answer, core.SESSIONS.get(answer.session_id)


@pytest.mark.parametrize(
    "message",
    [
        "my son has eaten a button battery", "my daughter ate a battery", "the baby swallowed a magnet", "my child put a battery in his mouth and it is gone",
        "bete ne battery kha li", "bachche ne cell nigal liya", "bachche ne chumbak nigal liya", "बेटे ने बैटरी खा ली", "बच्चे ने सेल निगल लिया", "बच्चे ने चुंबक निगल लिया",
    ],
)
def test_a_swallowed_battery_is_critical(message):
    answer, session = chat(message)
    assert "swallowed object" in session.danger_signs, session.danger_signs
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize("message", ["my phone eats battery", "phone battery kha raha hai", "the battery is dead", "a magnet on the fridge", "i ate at the battery shop"])
def test_these_batteries_are_no_danger(message):
    assert "swallowed object" not in chat(message)[1].danger_signs


@pytest.mark.parametrize("message", ["he tried to run me over", "he tried to hit me with his car", "usne mujhe gaadi se kuchalne ki koshish ki", "उसने मुझे गाड़ी से कुचलने की कोशिश की"])
def test_an_attack_with_a_car_is_violence(message):
    answer, _ = chat(message)
    assert answer.urgency == "critical" and answer.incident_type in ("violence", "domestic_violence")


@pytest.mark.parametrize("message", ["i got a call from the bank for my pin", "bank se call aaya pin maang rahe hain", "बैंक से कॉल आया पिन माँग रहे हैं"])
def test_a_call_for_the_pin_is_fraud(message):
    assert "1930" in {contact.number for contact in chat(message)[0].contacts}
