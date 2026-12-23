"""An old date says nothing about a problem that is happening now. The messages were made up by an AI."""

import pytest

from app import core
from app.schemas import ChatRequest


def urgency(message):
    return core.chat(ChatRequest(message=message)).urgency


@pytest.mark.parametrize(
    "message",
    [
        "my father has high fever, he had surgery 2 months ago",
        "my mother is vomiting, she had an operation last month",
        "my wife is pregnant and has fever, we married last year",
        "mom keeps vomiting. operation was 3 weeks ago",
        "I had an accident 2 months ago and my leg hurts",
        "I had an accident 2 months ago, my leg pains",
        "someone is harassing me, we broke up 2 months ago",
        "he threatens me, he got out of jail 2 months ago",
        "fraud last month, they keep calling me",
        "papa ko tez bukhar hai, 2 mahine pehle operation hua tha",
        "papa ko bukhar h, 2 mahine pehle operation hua tha",
        "koi mujhe blackmail kar raha hai, 2 mahine pehle photo bheji thi",
        "main bimar hoon, 3 hafte pehle dengue hua tha",
        "पापा को बुखार है, 2 महीने पहले ऑपरेशन हुआ था",
        "मैं बीमार हूं, 3 हफ्ते पहले डेंगू हुआ था",
        "कोई मुझे ब्लैकमेल कर रहा है, 2 महीने पहले फोटो भेजी थी",
    ],
)
def test_a_problem_of_today_is_never_normal(message):
    assert urgency(message) in ("urgent", "critical")


@pytest.mark.parametrize(
    "message",
    [
        "my accident was 3 weeks ago, how do I claim insurance",
        "I lost money in a scam last month",
        "mera accident 2 mahine pehle hua tha",
        "तीन हफ़्ते पहले खाते से पैसे कट गए",
        "I was robbed 3 weeks ago in the morning",
    ],
)
def test_something_that_is_over_stays_normal(message):
    assert urgency(message) == "normal"
