"""Somebody controls the phone or listens. Discreet mode must start in all three languages. All messages are made up."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


@pytest.mark.parametrize(
    "message",
    [
        "pati phone check karta hai",
        "woh mera phone dekhta hai",
        "वो मेरा फ़ोन देखता है",
        "पति मेरा फ़ोन चेक करते हैं",
        "he has my phone password",
        "he put an app on my phone",
        "i cant talk he is listening",
        "woh sun raha hai main bol nahi sakti",
        "वह सुन रहा है, मैं बोल नहीं सकती",
        "if he sees this he will kill me",
        "i want to go to my mothers house but he wont let me",
        "he is coming home in 10 minutes and i want to leave",
        "he is asleep now, he hit me today",
        "he hit me today, he is asleep now",
        "he will be back in ten minutes, he hits me",
        "do not call me, he will hear, he beats me",
        "can he see this chat, he hits me",
        "my husband installed an app that shows my location",
        "my mother in law listens to my calls",
        "woh abhi so raha hai, usne mujhe maara",
        "वो अभी सो रहा है, उसने मुझे मारा",
    ],
)
def test_discreet_mode_starts(message):
    answer = core.chat(ChatRequest(message=message))
    assert answer.discreet_mode, answer.incident_type
    assert "181" in {contact.number for contact in answer.contacts}


@pytest.mark.parametrize(
    "message",
    [
        "I put an app on my phone",
        "he is asleep now",
        "he will be back in ten minutes",
        "can he see this chat",
        "my husband installed a new app for music",
        "my mother in law listens to music",
        "woh so raha hai",
        "he has my phone number",
        "he is listening to music",
        "woh gaana sun raha hai",
        "main apna phone check karta hu",
        "he is coming home in 10 minutes",
        "phone mein video dekhta hu",
        "she wont let me win",
        "I cant talk, I am in a meeting",
    ],
)
def test_calm_words_near_them(message):
    assert rules.detect_incident(message) != "domestic_violence"
