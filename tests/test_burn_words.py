"""The burn guide says "no ice, no toothpaste, do not pull off what is stuck". It must show when somebody is about to do that."""

import pytest

from app import core
from app.schemas import ChatRequest


def guide(message):
    return core._guide(core.SESSIONS.get(core.chat(ChatRequest(message=message)).session_id))


@pytest.mark.parametrize(
    "message",
    [
        "his shirt is stuck to the burn", "i put ice on the burn", "burn from an iron, i put toothpaste on it", "can i put butter on a burn",
        "hot tar on his hand", "jale par barf laga du kya", "jale hue par toothpaste lagaya", "जले पर बर्फ लगाऊँ क्या", "जले हुए पर टूथपेस्ट लगाया",
        "kapda jale par chipak gaya",
    ],
)
def test_the_burn_guide_shows(message):
    assert guide(message) == "burn"


@pytest.mark.parametrize("message", ["i put acid on the burn pile", "the burn on my shirt", "i like toothpaste", "ice cream", "put butter on the bread", "sunburn cream price", "dil jale par"])
def test_no_burn_guide_here(message):
    assert guide(message) != "burn"


@pytest.mark.parametrize("message", ["baby 3 months choking on milk", "3 months baby choking", "3 mahine ke bachche ke gale mein kuch atak gaya", "infant 5 months choking"])
def test_a_choking_baby_with_its_age_first(message):
    assert guide(message) == "choking_baby"


def test_the_age_is_not_the_months_of_a_pregnancy():
    assert guide("i am 5 months pregnant and my husband is choking") != "choking_baby"
    assert guide("my child 3 years 2 months choking") != "choking_baby"
