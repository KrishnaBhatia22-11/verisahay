"""The 8 guides that Krishna approved on 24 December 2026. Every message is made up."""

import re
from pathlib import Path

import pytest

from app import core, sources
from app.replies import BLEEDING_STEP, FOR_THE_USER, REPLIES, RIGHTS
from app.schemas import ChatRequest

APPROVED = (Path(__file__).parent / "approved_guides.md").read_text(encoding="utf-8")
DOC = (Path(__file__).parent.parent / "docs" / "GUIDE_SOURCES.md").read_text(encoding="utf-8")
SECTIONS = dict(re.findall(r"^### (\w+)\n(.*?)(?=^### |\Z)", APPROVED, re.S | re.M))
LANGUAGES = ("english", "hindi", "hinglish")


def talk(*messages, language=None):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session, language=language))
        session = answer.session_id
    return answer


def guide(answer):
    """The guide whose steps are all shown, for them or for "you"."""
    shown = set(steps(answer))
    found = {key for replies in (REPLIES, FOR_THE_USER) for key in SECTIONS if key in replies and set(replies[key][answer.language].steps) <= shown}
    return found.pop() if len(found) == 1 else str(found)


def numbers(answer):
    return [contact.number for contact in answer.contacts]


def steps(answer):
    """The number in "repeat step 2" moves when steps come first, see test_repeat_means_the_step_with_the_inhaler."""
    return [re.sub(r"(step|कदम) \d", r"\1 2", step.text) for step in answer.steps]


@pytest.mark.parametrize("key", SECTIONS)
def test_the_english_is_the_approved_text(key):
    reply, text = REPLIES[key]["english"], SECTIONS[key]
    assert reply.text == re.search(r"^Reply: (.*)$", text, re.M)[1]
    assert list(reply.steps) == re.findall(r"^\d\. (.*)$", text, re.M)
    assert reply.question == re.search(r"^Question: (.*)$", text, re.M)[1]
    assert text.strip() in DOC


@pytest.mark.parametrize("key", SECTIONS)
def test_the_sources_are_the_ones_in_the_source_file(key):
    part = re.search(rf"^### {key}\n(.*?)(?=^### |^## )", DOC, re.S | re.M)[1]
    line = re.search(r"^Sources?: (.*?)(?:\. |\.?$)", part, re.M)[1]
    used = {name for step in sources.STEP_SOURCES[key] for name in step} - {sources.OWN_CAUTION}
    assert used == set(re.findall(r"S\d+", line)) and used


def test_what_no_page_says_is_marked_as_own_caution():
    marked = {(key, number) for key in SECTIONS for number, names in enumerate(sources.STEP_SOURCES[key], 1) if sources.OWN_CAUTION in names}
    wanted = {("chemical_burn", 4), ("chemical_eye", 2), ("heatstroke", 4), ("nosebleed", 4), ("ill_baby", 5), ("swallowed_object", 2), ("swallowed_object", 5)}
    assert wanted <= marked


def test_things_that_are_left_out_on_purpose():
    everything = " ".join(part for by_language in REPLIES.values() for reply in by_language.values() for part in (reply.text, *reply.steps))
    assert not re.search(r"honey|shahad|शहद|tourniquet|टूर्निकेट", everything, re.I)


MESSAGES = {
    "chemical_burn": ["bleach spilled on his skin", "a chemical burned his arm", "उसके हाथ पर केमिकल गिर गया", "phenyl uske haath par gir gaya", "tezaab uske pair par gir gaya", "someone threw acid on her face"],
    "chemical_eye": ["bleach went into his eye", "toilet cleaner splashed in her eyes", "उसकी आंख में चूना चला गया", "bachche ki aankh mein harpic chala gaya", "acid went in his eye"],
    "heatstroke": ["he has heatstroke", "he worked in the sun and is confused now", "पापा को लू लग गई", "papa ko loo lag gayi hai"],
    "nosebleed": ["her nose is bleeding", "my son has a nosebleed", "उसकी नाक से खून आ रहा है", "bhai ki naak se khoon aa raha hai"],
    "asthma_attack": ["my son has an asthma attack", "her asthma is getting worse", "भाई को अस्थमा का अटैक आया है", "behen ko dama ka attack aaya hai", "भाई को दमे का दौरा पड़ा है"],
    "severed_part": ["his finger was cut off", "her thumb got chopped off", "उसकी उंगली कटकर अलग हो गई", "uski ungli kat kar alag ho gayi"],
    "ill_baby": ["my baby is limp and not feeding", "newborn has fever 39", "नवजात दूध नहीं पी रहा और सुस्त है", "2 mahine ke bachche ko bukhar hai", "my baby has a rash that does not fade"],
    "swallowed_object": ["my son swallowed a coin", "my daughter ate a battery", "बच्चे ने चुंबक निगल लिया", "bachche ne battery nigal li"],
}
CASES = [(key, message) for key, found in MESSAGES.items() for message in found]


@pytest.mark.parametrize("key, message", CASES)
def test_the_right_guide(key, message):
    answer = talk(message)
    assert guide(answer) == key, (answer.reply, steps(answer))
    assert "112" in numbers(answer)[0] and answer.urgency in ("critical", "urgent")
    if answer.urgency == "critical":
        assert "112" in steps(answer)[1 if answer.incident_type in ("violence", "domestic_violence") else 0]


OWN = {
    "chemical_burn": "acid fell on my hand", "chemical_eye": "bleach went into my eye", "heatstroke": "i have heatstroke",
    "nosebleed": "my nose is bleeding", "asthma_attack": "i have an asthma attack", "severed_part": "my finger was cut off",
    "swallowed_object": "i swallowed a coin",
}


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("key", OWN)
def test_the_guide_speaks_to_the_patient(key, language):
    answer = talk(OWN[key], language=language)
    own = FOR_THE_USER[key][language]
    assert [step for step in steps(answer) if step in own.steps] == list(own.steps)
    assert answer.reply.endswith(own.text)


@pytest.mark.parametrize(
    "message",
    ["the bleach spilled on the floor", "acidity since morning", "dust in my eye", "the heat is too much today", "my nose is blocked",
     "where can i buy an inhaler", "my baby is sleeping", "i cut off his phone call", "the battery is dead", "chemistry exam tomorrow", "eye test tomorrow",
     "what is asthma", "dhoop bahut tez hai", "आज बहुत गर्मी है"],
)
def test_everyday_messages_get_no_new_guide(message):
    answer = talk(message)
    assert guide(answer) not in SECTIONS and answer.urgency != "critical"


# --- chemicals


@pytest.mark.parametrize("message", ["someone threw acid on me", "a man threw acid on her face", "usne us par tezaab phenka", "उसने उस पर तेज़ाब फेंका"])
def test_an_acid_attack_keeps_the_violence_help(message):
    answer = talk(message)
    assert guide(answer) == "chemical_burn" and answer.urgency == "critical" and answer.incident_type == "violence"
    assert numbers(answer) == ["112", "181", "1098", "15100"]
    shown, violence = steps(answer), REPLIES["violence"][answer.language].steps
    assert shown[0] == violence[0] and "112" in shown[1] and violence[3] in shown
    rights = " ".join(shown)
    assert RIGHTS["zero_fir"][answer.language] in rights and RIGHTS["fir_refused"][answer.language] in rights


@pytest.mark.parametrize(
    "message",
    ["my husband threw acid on me", "my father in law poured acid on my hands", "my brother threw acid on my face", "acid was thrown on me by my husband", "my husband attacked me with acid",
     "pati ne mujh par tezaab phenka", "devar ne mere chehre par tezaab daal diya", "पति ने मुझ पर तेज़ाब फेंका", "ससुर ने मेरे ऊपर तेजाब डाल दिया"],
)
def test_acid_thrown_by_the_family(message):
    answer = talk(message)
    assert answer.urgency == "critical" and answer.incident_type == "domestic_violence" and answer.discreet_mode
    assert guide(answer) == "chemical_burn" and "112" in answer.reply
    assert numbers(answer)[0] == "112" and {"181", "14490"} <= set(numbers(answer))
    assert steps(answer)[0] == REPLIES["violence"][answer.language].steps[0] and "112" in steps(answer)[1]


def test_acid_on_the_floor_stays_critical_and_gets_no_guide():
    answer = talk("acid on the kitchen floor")
    assert answer.urgency == "critical" and guide(answer) not in SECTIONS


def test_acid_thrown_on_a_child():
    answer = talk("a man threw acid on my 7 year old daughter")
    assert guide(answer) == "chemical_burn" and "1098" in numbers(answer)


@pytest.mark.parametrize("message", ["he says he will throw acid on my face", "woh mujh par tezaab phenkne ki dhamki de raha hai"])
def test_a_threat_with_acid_gets_no_first_aid(message):
    answer = talk(message)
    assert guide(answer) not in SECTIONS and answer.urgency == "critical" and "181" in numbers(answer)


@pytest.mark.parametrize("message", ["acid fell on my hand", "tezaab haath par gir gaya", "उसके हाथ पर तेजाब गिर गया"])
def test_spilled_acid_is_an_accident(message):
    answer = talk(message)
    assert answer.incident_type == "medical_emergency" and answer.urgency == "critical" and guide(answer) == "chemical_burn"


def test_drunk_acid_is_poison():
    assert guide(talk("my child drank acid")) not in SECTIONS


def test_a_chemical_on_the_skin_and_in_the_eye():
    for answer in (talk("a chemical burned his arm", "yes"), talk("acid fell on his face and into his eyes")):
        assert guide(answer) == "chemical_burn" and REPLIES["chemical_eye"]["english"].steps[0] in steps(answer)


# --- heat, nose


def test_heatstroke_is_critical_and_an_answer_keeps_the_cooling():
    assert talk("he has heatstroke").urgency == "critical"
    answer = talk("he has heatstroke", "no")
    assert answer.urgency == "critical" and guide(answer) == "heatstroke"


@pytest.mark.parametrize("message", ["nosebleed", "my son has a nosebleed", "nakseer phoot gayi", "नकसीर फूट गई"])
def test_a_nosebleed_is_urgent(message):
    answer = talk(message)
    assert answer.urgency == "urgent" and guide(answer) == "nosebleed"


@pytest.mark.parametrize("messages", [["he hit his head and his nose is bleeding"], ["my son has a nosebleed", "yes"], ["nosebleed after a fall on the head"], ["my son has a nosebleed", "he hit his head"]])
def test_after_a_hit_the_head_injury_guide_wins(messages):
    answer = talk(*messages)
    assert set(REPLIES["head_injury"]["english"].steps) <= set(steps(answer)) and guide(answer) not in SECTIONS


@pytest.mark.parametrize("message", ["blood is coming from his nose and mouth", "someone punched me and my nose is bleeding", "her nose is bleeding and she is unconscious"])
def test_more_than_a_nosebleed(message):
    answer = talk(message)
    assert guide(answer) != "nosebleed" and answer.urgency == "critical"


# --- asthma


@pytest.mark.parametrize(
    "messages",
    [["asthma hai aur saans nahi le pa raha"], ["he has an asthma attack and cannot breathe"], ["asthma attack and she cannot speak"], ["mummy ko asthma hai", "saans nahi aa rahi"], ["my son has an asthma attack", "no"],
     ["asthma attack and there is no inhaler"], ["asthma ka attack hai aur bol nahi pa raha"], ["अस्थमा का अटैक है और बोल नहीं पा रहा"]],
)
def test_no_air_or_no_inhaler_is_critical_and_112_comes_first(messages):
    answer = talk(*messages)
    assert answer.urgency == "critical" and guide(answer) == "asthma_attack"
    assert "112" in answer.reply and answer.reply.index("112") < answer.reply.index(REPLIES["asthma_attack"][answer.language].text)
    assert "112" in steps(answer)[0] and "10" not in steps(answer)[0]


@pytest.mark.parametrize("message", ["my son has an asthma attack", "asthma attack and she cannot speak", "I have an asthma attack and cannot breathe"])
@pytest.mark.parametrize("language", LANGUAGES)
def test_repeat_means_the_step_with_the_inhaler(message, language):
    shown = [step.text for step in talk(message, language=language).steps]
    again = next(step for step in shown if re.search(r"(?:step|कदम) \d", step))
    number = int(re.search(r"(?:step|कदम) (\d)", again)[1])
    assert "60" in shown[number - 1]


def test_an_asthma_attack_is_urgent_and_names_112():
    answer = talk("my son has an asthma attack")
    assert answer.urgency == "urgent" and any("112" in step for step in steps(answer))


def test_nobody_gives_an_inhaler_to_somebody_who_does_not_breathe():
    assert guide(talk("he has asthma and he is unconscious")) != "asthma_attack"
    assert guide(talk("he has asthma and stopped breathing")) != "asthma_attack"
    assert guide(talk("asthma hai", "saans nahi aa rahi", "behosh ho gaya")) != "asthma_attack"
    assert guide(talk("asthma hai, saans nahi le raha")) != "asthma_attack"


# --- a cut-off part, a baby, a swallowed object


def test_a_cut_off_part_has_one_press_step():
    answer = talk("his finger was cut off and it is bleeding a lot")
    assert guide(answer) == "severed_part" and BLEEDING_STEP["english"] not in steps(answer)


@pytest.mark.parametrize("message", ["his hand is caught in a machine", "मेरा हाथ मशीन में फंस गया"])
def test_a_hand_in_a_machine_is_not_cut_off(message):
    assert guide(talk(message)) != "severed_part" and talk(message).urgency == "critical"


@pytest.mark.parametrize("message, urgency", [("newborn has fever 39", "critical"), ("my 2 month old baby has fever", "critical"), ("5 month old baby has fever of 39", "critical"), ("5 month old baby has fever", "urgent")])
def test_fever_in_a_small_baby(message, urgency):
    answer = talk(message)
    assert (guide(answer), answer.urgency) == ("ill_baby", urgency)


@pytest.mark.parametrize("message", ["my 9 year old son has fever", "baby stopped kicking in my belly", "my baby is not breathing", "my baby is choking"])
def test_no_baby_guide(message):
    assert guide(talk(message)) != "ill_baby"


@pytest.mark.parametrize("message", ["my father has high fever, he had surgery 2 months ago", "papa ko bukhar hai, 2 mahine pehle operation hua tha", "पापा को बुखार है, 2 महीने पहले ऑपरेशन हुआ था", "i have fever since 2 days"])
def test_a_date_is_not_the_age_of_a_baby(message):
    assert guide(talk(message)) != "ill_baby" and "very ill baby" not in core.triage(ChatRequest(message=message)).danger_signs


@pytest.mark.parametrize("message, key", [("my 8 month old baby swallowed a coin and cannot breathe", "choking_baby"), ("my 4 year old son swallowed a battery and cannot cry", "choking")])
def test_a_child_without_air_gets_the_choking_guide(message, key):
    answer = talk(message)
    assert set(REPLIES[key]["english"].steps) <= set(steps(answer)) and answer.urgency == "critical"


def test_first_an_object_and_then_no_air():
    answer = talk("my 3 year old son swallowed a magnet", "he cannot breathe")
    assert set(REPLIES["choking"]["english"].steps) <= set(steps(answer))


@pytest.mark.parametrize("message", ["my daughter ate a battery", "the baby swallowed a magnet", "bachche ne battery nigal li", "बच्चे ने चुंबक निगल लिया"])
def test_a_battery_or_a_magnet_is_critical(message):
    assert talk(message).urgency == "critical"


@pytest.mark.parametrize("key, message", CASES)
def test_a_later_calm_message_changes_nothing(key, message):
    first, later = talk(message), talk(message, "sab theek hai ab, he is fine now")
    assert later.urgency == first.urgency
