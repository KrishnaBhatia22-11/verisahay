"""Could a guide do harm in the wrong case? The steps that keep the helper alive must win. All messages are made up."""

import pytest

from app import core, guide_rules, rules
from app.schemas import ChatRequest


def steps_after(*messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    return answer, " ".join([answer.reply, *(step.text for step in answer.steps)]).lower()


@pytest.mark.parametrize(
    "messages",
    [
        ["he burned his hand on a live wire and is still holding it"],
        ["electric burn on his hand from a wire"],
        ["he fell in water and touched an electric wire"],
        ["he got an electric shock and hit his head"],
        ["he got an electric shock", "he had a seizure"],
        ["his hand is burned", "it was an electric shock, he is still touching the wire"],
    ],
)
def test_do_not_touch_wins_over_every_other_guide(messages):
    answer, text = steps_after(*messages)
    assert "do not touch the person" in text and "112" in answer.steps[0].text


def test_no_switches_wins_over_a_burn():
    assert guide_rules.choose({"gas_leak", "burn"}, ["gas leak"], "other") == "gas_leak"


def test_two_other_guides_still_give_the_general_reply():
    assert guide_rules.choose({"burn", "seizure"}, ["seizure"], "other") is None


@pytest.mark.parametrize("message", ["dog bit off his finger", "the dog bit his finger off", "kutte ne ungli kaat ke alag kar di"])
def test_a_finger_bitten_off_is_critical(message):
    answer, _ = steps_after(message)
    assert answer.urgency == "critical" and "112" in answer.steps[0].text


def test_choking_on_smoke_gets_no_back_blows():
    answer, text = steps_after("we are choking on smoke")
    assert answer.urgency == "critical" and "between the shoulder" not in text and "back blows" not in text
    assert "fire" in rules.danger_signs("we are choking on smoke")


def test_an_unknown_bite_is_medical_without_a_wound_washing_guide():
    answer, text = steps_after("something bit me in the grass and it is swelling")
    assert answer.incident_type == "medical_emergency" and "wash" not in text


@pytest.mark.parametrize(
    "messages",
    [
        ["he is bleeding", "a knife is stuck in him"],
        ["he is bleeding", "there is glass in it"],
        ["she is bleeding a lot", "the rod is still inside"],
        ["khoon beh raha hai", "kaanch andar hai"],
        ["खून बह रहा है", "चाकू अंदर है"],
    ],
)
def test_an_object_named_later_is_not_pressed_on(messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    assert core.SESSIONS.get(session).stuck
    text = " ".join(step.text for step in answer.steps)
    assert "do not pull it out" in text or "bahar na" in text or "बाहर न" in text or "na nikaal" in text


def test_a_bite_that_was_a_snake_gets_no_washing():
    answer, text = steps_after("dog bite", "no it was a snake")
    assert answer.urgency == "critical" and "wash" not in text


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("my son is in the river", "drowning"),
        ("he is lying under a wire", "fallen electric wire"),
        ("fits", "seizure"),
    ],
)
def test_short_facts(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize("message", ["burn", "burned", "jal gaya haath"])
def test_the_word_burn_alone_gets_its_guide(message):
    assert "burn" in guide_rules.hints(message)


@pytest.mark.parametrize("message", ["snake", "snake in the house", "saanp"])
def test_a_snake_alone_is_medical(message):
    assert rules.detect_incident(message) == "medical_emergency"


@pytest.mark.parametrize("message", ["this shirt fits", "the river is nice", "the dress fits me", "burn calories"])
def test_calm_short_words(message):
    assert not rules.danger_signs(message) and "burn" not in guide_rules.hints(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("allergy to penicillin and rash all over, throat tight", "severe allergy"),
        ("dawai se daane ho gaye aur gala band ho raha hai", "severe allergy"),
        ("burn on the private parts", "serious burn"),
        ("lift stuck with people and no air", "trapped or crushed"),
        ("my drink was spiked", "poisoning"),
        ("i feel like nothing matters anymore", "self-harm"),
        ("they want to marry me off, i am 16", "child abuse"),
    ],
)
def test_more_facts_that_were_missed(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("he was pulled out of the water and is breathing", "medical_emergency"),
        ("burned throat after swallowing hot food", "medical_emergency"),
        ("bitten by a man", "medical_emergency"),
        ("they are forcing me to marry", "domestic_violence"),
        ("ghar wale zabardasti shaadi kar rahe hain", "domestic_violence"),
        ("घर वाले मेरी ज़बरदस्ती शादी कर रहे हैं", "domestic_violence"),
        ("i paid for a flat on olx and he vanished", "cyber_fraud"),
        ("i got a call saying my son is arrested send money", "cyber_fraud"),
    ],
)
def test_more_kinds_of_help(message, incident):
    assert rules.detect_incident(message) == incident


def test_a_fall_on_the_head_gets_the_head_guide():
    assert "head_injury" in guide_rules.hints("baby fell on head and is crying")


@pytest.mark.parametrize("message", ["my collar is tight at the throat", "I want to marry her", "my shaadi is next week", "the lift is slow", "the color of the car does not matter", "he paid for lunch"])
def test_calm_words_near_these(message):
    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("there is a thief in my kitchen", "break-in"),
        ("i can hear footsteps in my house and i am alone", "break-in"),
        ("he is foaming", "seizure"),
        ("there was a fight and he is lying on the ground", "unconscious"),
        ("my husband has locked the kids and wont open", "child abuse"),
        ("my son swallowed a lizard", "swallowed object"),
        ("usne mujhe seedhiyon se dhakka diya", "serious injury"),
    ],
)
def test_facts_from_the_sixth_round(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("auto wala mujhe touch kar raha hai", "violence"),
        ("my stomach hurts so bad i cant stand", "medical_emergency"),
        ("my period wont stop its been 2 weeks", "medical_emergency"),
        ("bachche ke kaan mein keeda chala gaya", "medical_emergency"),
        ("child has a bead in the nose", "medical_emergency"),
        ("my eyes are yellow", "medical_emergency"),
    ],
)
def test_kinds_of_help_from_the_sixth_round(message, incident):
    assert rules.detect_incident(message) == incident


@pytest.mark.parametrize("message", ["the dog is lying on the floor", "a book is lying on the ground", "I locked the door", "the coffee is foaming", "my son swallowed his food"])
def test_calm_words_near_the_sixth_round(message):
    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    [
        "i am 7 months pregnant and my face and hands are swollen",
        "main 7 mahine ki pregnant hu aur chehra aur haath sooj gaye hain",
        "मैं 7 महीने की गर्भवती हूँ और चेहरा और हाथ सूज गए हैं",
    ],
)
def test_swelling_in_pregnancy_gets_no_allergy_guide(message):
    assert "severe_allergy" not in guide_rules.hints(message)
    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical" and "112" in answer.steps[0].text


@pytest.mark.parametrize("message", ["i am pregnant and ate prawns and my throat is swelling", "a bee stung me, i am pregnant and my face is swollen", "she is pregnant and allergic to nuts, her lips are swollen"])
def test_an_allergy_in_pregnancy_keeps_its_guide(message):
    assert "severe_allergy" in guide_rules.hints(message)


@pytest.mark.parametrize("message", ["black vomit", "kaali ulti ho rahi hai", "काली उल्टी हो रही है"])
def test_black_vomit_is_not_pressed_on(message):
    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical"
    assert not any("ress firmly" in step.text or "daba" in step.text or "दबा" in step.text for step in answer.steps)


@pytest.mark.parametrize("message", ["a wild boar attacked a farmer", "jangli suar ne kisan par hamla kiya", "a leopard attacked my father", "जंगली सूअर ने किसान पर हमला किया"])
def test_a_wild_animal_is_no_attacker(message):
    assert rules.detect_incident(message) == "medical_emergency"


@pytest.mark.parametrize("message", ["us suar ne mujhe maara", "उस सूअर ने मुझे मारा", "that animal of a husband beats me"])
def test_an_insult_stays_an_attacker(message):
    assert rules.detect_incident(message) in ("violence", "domestic_violence")


@pytest.mark.parametrize("message", ["an iron rod went through his leg", "lohe ki rod uske pair ke aar paar ho gayi", "लोहे की रॉड उसके पैर के आर पार हो गई"])
def test_nobody_presses_on_a_rod_through_the_leg(message):
    from app.replies import BLEEDING_STEP, REPLIES, STUCK_STEP

    steps = {step.text for step in core.chat(ChatRequest(message=message)).steps}
    pressing = {*BLEEDING_STEP.values(), *(reply.steps[2] for reply in REPLIES["violence"].values())}
    assert steps & set(STUCK_STEP.values()) and not steps & pressing
