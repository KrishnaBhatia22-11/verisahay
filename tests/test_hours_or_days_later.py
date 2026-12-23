"""It happened hours or days ago, and now it gets worse. All messages are made up."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("i fell yesterday and today i have a bad headache and vomiting", "head injury"),
        ("kal gir gaya tha, aaj sar dard aur ulti hai", "head injury"),
        ("कल गिर गई थी, आज सिर दर्द और उल्टी है", "head injury"),
        ("i was in an accident 3 days ago and my belly is hard and hurts", "serious injury"),
        ("पिछले हफ़्ते गिरा था, अब पैर सुन्न है", "serious injury"),
        ("he fell last week and now his legs are numb", "serious injury"),
        ("i took pills yesterday and now my stomach hurts", "overdose"),
    ],
)
def test_it_gets_worse_later(message, sign):
    assert sign in rules.danger_signs(message)
    assert core.chat(ChatRequest(message=message)).urgency == "critical"


@pytest.mark.parametrize(
    "message",
    ["i got electric shock an hour ago and heart is beating strange", "my heart is beating very fast", "his heart stopped beating"],
)
def test_a_beating_heart_is_not_an_attack(message):
    assert rules.detect_incident(message) == "medical_emergency"


@pytest.mark.parametrize(
    "message",
    ["he is beating me and my heart is beating fast", "he broke my heart and beats me", "he has no heart beats me daily", "my husband beats my chest"],
)
def test_a_beating_with_a_heart_is_still_an_attack(message):
    assert rules.detect_incident(message) in ("violence", "domestic_violence")


@pytest.mark.parametrize("message", ["he drowned yesterday but is coughing now", "he was pulled out of the river and is coughing", "she was pulled out of the pool"])
def test_a_rescued_person_needs_a_doctor(message):
    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical"
    assert any("needs a doctor" in step.text for step in answer.steps)


@pytest.mark.parametrize("message", ["i have a headache", "the leaves fell yesterday", "I took my pills yesterday and I feel good", "my belly is full"])
def test_calm_words_near_them(message):
    assert not rules.danger_signs(message)
