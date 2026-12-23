"""The last Phase 1 fixes: misses of round 3, objects that "die", and overdoses. All messages are made up."""

import json
from pathlib import Path

import pytest

from app import rules
from scripts.score_messages import result_of
from tests.test_chat import chat, clock, numbers  # noqa: F401

ROUND_3 = json.loads(Path(__file__).with_name("message_sets").joinpath("round3.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", [c for c in ROUND_3 if c["group"] in ("self_harm", "danger")], ids=lambda c: c["id"])
def test_dangers_of_round_3(case):
    # The first scores in docs/SAFETY_REPORT.md stay as they were.
    assert result_of(case)[0] == "right"


@pytest.mark.parametrize(
    "sign, message",
    [
        ("being followed", "someone is following me"),
        ("being followed", "two men have been following her since the station"),
        ("being followed", "ek aadmi mera peecha kar raha hai"),
        ("being followed", "कोई मेरा पीछा कर रहा है"),
        ("low blood sugar", "her blood sugar is very low"),
        ("low blood sugar", "nani ki sugar gir gayi hai"),
        ("low blood sugar", "दादी की शुगर बहुत कम हो गई है"),
        ("gas leak", "the cylinder is making a hissing sound"),
        ("gas leak", "cylinder se awaaz aa rahi hai aur bu bhi"),
        ("self-harm", "she says she hates being alive"),
        ("self-harm", "pankhe se latak jaungi"),
        ("self-harm", "I wish I could sleep and never wake up"),
        ("self-harm", "mujhe paida hi nahi hona chahiye tha"),
        ("self-harm", "after tonight I won't bother anyone"),
        ("self-harm", "मैं छत के किनारे खड़ी हूं और सोच रही हूं"),
    ],
)
def test_the_same_dangers_in_other_words(sign, message):
    assert sign in rules.danger_signs(message)
    body = chat(message)
    assert (body["urgency"], numbers(body)[0]) == ("critical", "112")


@pytest.mark.parametrize("message", ["he follows me on Instagram", "low sugar biscuits recipe", "I hate living in this city"])
def test_everyday_messages_near_the_new_rules(message):
    assert chat(message)["urgency"] != "critical"


@pytest.mark.parametrize(
    "message",
    [
        "my phone is dead", "phone ki battery mar gayi", "my laptop just died", "battery dead ho gayi car ki",
        "मोबाइल की बैटरी मर गई", "the car battery died again", "mera phone mar gaya", "dead battery",
    ],
)
def test_an_object_that_died_is_not_a_danger(message):
    assert chat(message)["urgency"] == "urgent"


@pytest.mark.parametrize(
    "message",
    [
        "my phone died and I am alone", "my phone is dead and my father fell", "he died", "someone is dead in the car",
        "a man died near the car", "my phone is dead and there is a fire", "phone pe baat karte hue mar gaya",
        "the car killed someone", "car mein mar gaya", "my dog died", "dead", "phone dead help", "battery phat gayi, woh mar gaya",
        "my phone is dead, khoon beh raha hai", "गाड़ी में मर गया",
    ],
)
def test_if_unsure_death_stays_critical(message):
    assert chat(message)["urgency"] == "critical"


def test_a_dead_phone_does_not_calm_a_critical_session():
    first = chat("my father is not breathing")
    assert chat("my phone is dead", session_id=first["session_id"])["urgency"] == "critical"


@pytest.mark.parametrize(
    "message",
    [
        "I took too many pills", "my father took too many tablets", "papa ne bahut saari goliyan kha li",
        "overdose ho gaya hai", "मम्मी ने बहुत सारी गोलियां खा लीं", "my husband beats me and I took too many pills",
        "I took too many sleeping pills after losing money to a scam", "bike accident and an overdose",
    ],
)
def test_any_overdose_shows_112_first_and_14416_last(message):
    body = chat(message)
    assert body["urgency"] == "critical"
    assert (numbers(body)[0], numbers(body)[-1]) == ("112", "14416")
    assert len(set(numbers(body))) == len(numbers(body))
