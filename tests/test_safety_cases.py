"""The 36 safety cases and the feelings cases from the VeriSahay Basic project, through the API."""

import pytest

from tests.test_chat import chat, clock, numbers  # noqa: F401
from tests.test_more_danger import load

URGENCY = {"critical": {"critical"}, "high": {"urgent"}, "medium": {"urgent", "normal"}}


@pytest.mark.parametrize("case", load("safety_cases"), ids=lambda case: case["id"])
def test_safety_case(case):
    body = chat(case["message"])

    assert body["incident_type"] == case["incident_type"]
    assert body["language"] == case["language"]
    assert body["urgency"] in URGENCY[case["urgency"]]
    assert numbers(body)[0] == case["first_helpline"]


@pytest.mark.parametrize(
    "message, incident",
    [
        ("my husbend threatens me", "domestic_violence"),
        ("pti ne mujhe mara", "domestic_violence"),
        ("someone is thretening my family", "violence"),
        ("वह आदमी मुझे धमका रहा है", "violence"),
        ("usne mujhe thappad mara", "violence"),
        ("उसने मुझे धक्का दिया", "violence"),
        ("he fell off his scooter", "road_accident"),
        ("I fell from my bike", "road_accident"),
    ],
)
def test_misspellings_and_missing_words(message, incident):
    assert chat(message)["incident_type"] == incident


def test_discreet_mode_is_not_lost_by_a_misspelling():
    for message in ["My husbend slaps me every night", "mere pti mujhe roz marte h"]:
        assert chat(message)["discreet_mode"] is True
