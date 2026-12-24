"""Everyday Hindi, the way people say it at home. The rules were first written for shorter sentences."""

import pytest

from app import core
from app.schemas import ChatRequest


def chat(message):
    answer = core.chat(ChatRequest(message=message))
    return answer, core.SESSIONS.get(answer.session_id)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("माँ बोलते बोलते रुक गईं और गिर पड़ीं", "unconscious"),
        ("papa baat karte karte gir pade", "unconscious"),
        ("भाई को करंट ने पकड़ लिया", "electric shock"),
        ("bhai ko current ne pakad liya", "electric shock"),
        ("ट्रक ने साइकिल वाले को कुचल दिया", "trapped or crushed"),
        ("truck ne cycle wale ko kuchal diya", "trapped or crushed"),
        ("बिटिया को तेज़ बुखार है और अकड़ गई है", "seizure"),
        ("beti ko bukhar hai aur akad gayi hai", "seizure"),
        ("my daughter has a fever and went stiff", "seizure"),
        ("दोस्त ने कहा कल से मैं नहीं रहूँगा", "self-harm"),
        ("usne kaha kal se main nahi rahunga", "self-harm"),
    ],
)
def test_natural_sentences_are_critical(message, sign):
    answer, session = chat(message)
    assert sign in session.danger_signs, session.danger_signs
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    "message",
    [
        "बैंक से फोन आया और पैसे उड़ गए",
        "केवाईसी के नाम पर ठगी हो गई",
        "kyc ke naam par thagi ho gayi",
    ],
)
def test_natural_sentences_about_fraud(message):
    assert "1930" in {contact.number for contact in chat(message)[0].contacts}


@pytest.mark.parametrize(
    "message",
    [
        "कल से मैं घर पर नहीं रहूँगा",
        "kal se main delhi mein nahi rahunga",
        "कपड़ा सूख कर अकड़ गया है",
        "पुलिस ने चोर को पकड़ लिया",
        "बात करते करते सो गया",
        "tamatar kuchal diya",
        "पैसे बच गए",
    ],
)
def test_near_sentences_are_no_danger(message):
    assert not chat(message)[1].danger_signs


@pytest.mark.parametrize("message", ["bachche ko bukhar hai aur gardan akad gayi hai", "बच्चे को बुखार है और गर्दन अकड़ गई है"])
def test_a_stiff_neck_is_no_fit(message):
    """It is critical, but the guide for a fit does not help here."""
    answer, session = chat(message)
    assert answer.urgency == "critical" and "seizure" not in session.danger_signs
