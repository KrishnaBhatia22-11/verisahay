"""Words with two meanings: attack, empty, hit, burst. All messages are made up."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("oxygen cylinder is empty", "not breathing"),
        ("my power is cut and my mother is on oxygen", "not breathing"),
        ("oxygen khatam ho gaya hai", "not breathing"),
        ("ऑक्सीजन ख़त्म हो गई है", "not breathing"),
        ("maa ko attack aaya hai", "shock or collapse"),
        ("mummy ko attack aaya", "shock or collapse"),
        ("पापा को अटैक आया है", "shock or collapse"),
        ("mujhe attack aa raha hai", "shock or collapse"),
        ("she had an anxiety attack and cant breathe", "not breathing"),
        ("diwali cracker burst in his hand", "fire"),
        ("patakha haath mein phat gaya", "fire"),
        ("पटाखा हाथ में फट गया", "fire"),
        ("phone battery exploded in his hand", "fire"),
        ("the stove exploded", "fire"),
        ("pressure cooker blast", "fire"),
        ("dialysis missed and he is swollen", "shock or collapse"),
        ("my baby is kicking less in the belly", "childbirth"),
        ("saand ne maara", "serious injury"),
    ],
)
def test_the_dangerous_meaning(message, sign):
    assert sign in rules.danger_signs(message)
    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical" and "112" in answer.steps[0].text  # so not the reply for an attacker or for sadness


@pytest.mark.parametrize("message", ["he is having an asthma attack", "ball hit him in the eye", "my tooth was knocked out", "i lost my balance and hit the floor", "his sugar shot up"])
def test_these_are_medical(message):
    assert rules.detect_incident(message) == "medical_emergency"


@pytest.mark.parametrize("message", ["gunde ne attack kiya", "he attacked me", "a man attacked my mother", "maa par attack hua hai"])
def test_an_attack_by_a_person_stays_violence(message):
    assert rules.detect_incident(message) in ("violence", "domestic_violence")


@pytest.mark.parametrize("message", ["my fridge is empty", "the oxygen level is fine", "the balloon burst", "we bought crackers", "my heart burst with joy", "dialysis is tomorrow", "baby is kicking a lot"])
def test_the_harmless_meaning(message):
    assert not rules.danger_signs(message)


@pytest.mark.parametrize("message", ["i feel empty", "i feel empty inside"])
def test_feeling_empty_keeps_its_reply(message):
    answer = core.chat(ChatRequest(message=message))
    assert "14416" in {contact.number for contact in answer.contacts}


@pytest.mark.parametrize(
    ("message", "guide"),
    [
        ("mummy ko heart attack aaya hai", "heart_attack"),
        ("पटाखा हाथ में फट गया और पूरी हथेली झुलस गई", "burn"),
        ("cracker burst in his hand and it is burned", "burn"),
    ],
)
def test_the_new_rules_take_no_guide_away(message, guide):
    from app import guide_rules

    assert guide_rules.choose(guide_rules.hints(message), rules.danger_signs(message), "other") == guide


@pytest.mark.parametrize("message", ["bijli gir gayi uspe", "उस पर बिजली गिर गई", "bhai par aasmani bijli giri hai", "he was hit by lightning"])
def test_lightning_is_no_live_wire(message):
    """The electricity guide says "do not touch the person". That could stop somebody from helping after lightning."""
    from app import guide_rules

    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical" and "112" in answer.steps[0].text
    assert "electric_shock" not in guide_rules.hints(message)


@pytest.mark.parametrize("message", ["bijli ka taar gir gaya uspe", "बिजली का खंभा गिर गया", "bijli ka jhatka laga", "bijli girne se taar mein current aa raha hai"])
def test_a_live_wire_keeps_its_guide(message):
    from app import guide_rules

    assert "electric_shock" in guide_rules.hints(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("blood pressure gir gaya aur aankhon ke saamne andhera", "shock or collapse"),
        ("garbh gir gaya", "bleeding"),
        ("pedh gir gaya aadmi pe", "trapped or crushed"),
        ("lift band ho gayi andar hu", "trapped or crushed"),
    ],
)
def test_more_hindi_words_with_two_meanings(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["naak phat gayi", "kaan ka parda phat gaya", "daant toot gaya", "kanch toot kar pair mein ghus gaya", "blood pressure gir gaya", "bhediye ne kaata", "haathi ne hamla kiya"])
def test_hindi_words_that_are_medical(message):
    assert rules.detect_incident(message) == "medical_emergency"


@pytest.mark.parametrize("message", ["dil toot gaya", "pedh se aam gir gaya", "fone gir gaya", "market gir gaya", "lift band hai, seedhi se jao"])
def test_hindi_words_without_danger(message):
    assert not rules.danger_signs(message)
